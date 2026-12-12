"""Yakuniy imtihon va sertifikat.

Uç daraja: boşlanḡiç (1–4-sinf, Scratch), ōrta (5–9-sinf, Python), yuqori (10–11-sinf, C++ va algoritmlar).
Savollar ikki manbadan yiḡiladi:
- darslar va sinf sahifalaridagi :::quiz testlari (uç tilda, bir xil tartibda);
- content/exam/questions.json: “kod natijasini top”, “xatoli qatorni top” va amaliy topşiriqlar.

Firibgarlikdan himoya: tōḡri javoblar va amaliy topşiriqlarning kutilgan natijalari brauzerga yuborilmaydi.
Uriniş (savollar rōyxati va variantlar tartibi) bazada saqlanadi, javoblar serverda tekşiriladi,
har bir uriniş faqat bir marta yuboriladi, vaqt ham serverda nazorat qilinadi.

Ball va sertifikat faqat serverda hisoblanadi: brauzer faqat javoblarni yuboradi, “ball” kabi maydonlar e’tiborsiz qoladi.
Kiriş ixtiyoriy: foydalanuvçi Telegram/Google orqali kirgan bōlsa, uriniş va sertifikat uning akkauntiga
(user_id) boḡlanadi. Kirmagan bōlsa — sertifikat “şu ismli şaxs testdan ōtdi” degani, şaxsni tasdiqlamaydi.
"""

import html
import json
import math
import random
import re
import secrets
import threading
import time
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

import markdown
from flask import abort, current_app, jsonify, redirect, render_template, request, url_for

import auth
import community
import security
from i18n import DEFAULT_LANGUAGE, LANGUAGES, pick, translate
from render import BLOCK_RE, inline, parse_quiz, render_markdown

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
STATIC = ROOT / "static"

PASS_PERCENT = 70
GRACE_SECONDS = 60          # tarmoq keçikişi uçun vaqt tugaganidan keyingi qōşimça muhlat
POINTS = {"choice": 1, "output": 1, "bugline": 1, "code": 2}
TYPES = ("choice", "output", "bugline", "code")
START_LIMIT = (40, 600)     # bitta IP’dan 10 daqiqada kōpi bilan 40 ta uriniş (maktab sinfi bitta IP ortida bōlişi mumkin)

LEVELS = {
    "beginner": {
        "letter": "B", "icon": "🟢", "color": "#16a34a", "minutes": 30,
        # sinf → mavzuga mos bōlimlar tartibi (0 dan): kompyuter savodxonligi, HTML, SQL kabi bōlimlar kirmaydi
        "grades": {1: (2, 3), 2: (1, 2, 3), 3: (1, 2, 3), 4: (1, 2, 3)},
        "lessons": ("01-algoritmlar/algoritm-nima", "01-algoritmlar/blok-sxemalar"),
        "mix": {"choice": 18, "output": 4, "bugline": 3, "code": 0},
    },
    "middle": {
        "letter": "O", "icon": "🔵", "color": "#2563eb", "minutes": 45,
        "grades": {5: (2, 3), 6: (0, 1), 7: (0, 1, 2), 8: (0, 1), 9: (1, 3)},
        "lessons": (
            "02-ozgaruvchilar/ozgaruvchilar", "02-ozgaruvchilar/malumot-turlari", "02-ozgaruvchilar/kiritish-va-amallar",
            "02-ozgaruvchilar/string-metodlari", "03-shartlar/taqqoslash", "03-shartlar/if-else", "03-shartlar/murakkab-shartlar",
            "04-sikllar/for-sikli", "04-sikllar/while-sikli", "05-royxatlar/royxatlar", "05-royxatlar/indekslash",
            "06-funksiyalar/funksiyalar", "06-funksiyalar/parametrlar", "06-funksiyalar/return",
            "10-lugatlar/lugatlar", "10-lugatlar/toplamlar",
        ),
        "mix": {"choice": 18, "output": 6, "bugline": 4, "code": 2},
    },
    "advanced": {
        "letter": "Y", "icon": "🟣", "color": "#9333ea", "minutes": 50,
        "grades": {10: (0, 1, 2, 3), 11: (0, 1)},
        "lessons": ("04-sikllar/ichma-ich-sikllar",),
        "mix": {"choice": 16, "output": 7, "bugline": 5, "code": 2},
    },
}
LEVEL_BY_LETTER = {info["letter"]: name for name, info in LEVELS.items()}
CERT_ALPHABET = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"  # 0/O va 1/I adaşmasin
CERT_RE = re.compile(r"^YD-[BOY]-[2-9A-HJ-NP-Z]{8}$")
ATTEMPT_RE = re.compile(r"^[A-Za-z0-9_-]{20,40}$")
# Imtihonni darhol tōxtatadigan holatlar (exam.js aniqlaydi): boşqa varaq/ilova, boşqa oyna,
# sahifani yopiş/yangilaş, skrinşot tugmasi, çop etiş
ABORT_REASONS = ("hidden", "blur", "leave", "screenshot", "print")

_starts = {}
_starts_lock = threading.Lock()


# ---------------------------------------------------------------- savollar banki
def _heading_index(source):
    """Har bir qator uçun undan oldingi “## ” sarlavhalar soni (kod bloklari içidagilar hisoblanmaydi)."""
    result, count, fence = [], 0, False
    for line in source.split("\n"):
        if line.startswith("```"):
            fence = not fence
        elif not fence and line.startswith("## "):
            count += 1
        result.append(count)
    return result


def _quiz_items(relative):
    """Fayldagi barça testlar: [(bōlim tartibi, {til: savol})]. Til fayli bōlmasa ōzbekçasi olinadi."""
    per_lang = {}
    for lang in LANGUAGES:
        path = CONTENT / lang / relative
        if not path.is_file():
            continue
        source = path.read_text(encoding="utf-8").replace("\r\n", "\n")
        headings = _heading_index(source)
        found = []
        for match in BLOCK_RE.finditer(source):
            if match.group(1) != "quiz":
                continue
            section = headings[source.count("\n", 0, match.start())] - 1
            found.extend((section, question) for question in parse_quiz(match.group(3)))
        per_lang[lang] = found
    base = per_lang[DEFAULT_LANGUAGE]
    items = []
    for index, (section, question) in enumerate(base):
        texts = {}
        for lang, found in per_lang.items():
            same = len(found) == len(base) and found[index][1]["answer"] == question["answer"] \
                and len(found[index][1]["options"]) == len(question["options"])
            texts[lang] = found[index][1] if same else question
        items.append((section, texts))
    return items


def _choice(item_id, topic, texts):
    return {
        "id": item_id,
        "type": "choice",
        "topic": topic,
        "text": {lang: question["text"] for lang, question in texts.items()},
        "options": {lang: question["options"] for lang, question in texts.items()},
        "answer": texts[DEFAULT_LANGUAGE]["answer"],
    }


@lru_cache(maxsize=1)
def bank():
    """{"items": {id: savol}, "pools": {daraja: {tur: [id, …]}}} — birinçi murojaatda yiḡiladi."""
    items, pools = {}, {level: {kind: [] for kind in TYPES} for level in LEVELS}
    for level, info in LEVELS.items():
        for grade, sections in info["grades"].items():
            for index, (section, texts) in enumerate(_quiz_items(Path("sinflar") / f"{grade}.md")):
                if section not in sections:
                    continue
                item_id = f"g{grade}-{index}"
                items[item_id] = _choice(item_id, f"grade:{grade}:{section}", texts)
                pools[level]["choice"].append(item_id)
        for key in info["lessons"]:
            for index, (_section, texts) in enumerate(_quiz_items(Path(key + ".md"))):
                item_id = f"l:{key}#{index}"
                items[item_id] = _choice(item_id, f"lesson:{key}", texts)
                pools[level]["choice"].append(item_id)
    extra = json.loads((CONTENT / "exam" / "questions.json").read_text(encoding="utf-8"))
    for kind in ("output", "bugline", "code"):
        for item in extra[kind]:
            item = {**item, "type": kind}
            if kind == "output":
                item["answer"] = 0
            items[item["id"]] = item
            for level in item["levels"]:
                pools[level][kind].append(item["id"])
    return {"items": items, "pools": pools}


def question_count(level):
    return sum(LEVELS[level]["mix"].values())


def max_points(level):
    return sum(POINTS[kind] * count for kind, count in LEVELS[level]["mix"].items())


def build_attempt(level, rng=random):
    """Tasodifiy savollar va variantlar tartibi: [{"id", "perm"?}] — bazaga yoziladi."""
    data = bank()
    chosen = []
    for kind in TYPES:
        pool = data["pools"][level][kind]
        count = min(LEVELS[level]["mix"][kind], len(pool))
        for item_id in rng.sample(pool, count):
            entry = {"id": item_id}
            item = data["items"][item_id]
            if kind in ("choice", "output"):
                size = len(item["options"][DEFAULT_LANGUAGE] if kind == "choice" else item["options"])
                perm = list(range(size))
                rng.shuffle(perm)
                entry["perm"] = perm
            chosen.append(entry)
    # Test va kod savollari aralaş, amaliy topşiriqlar esa oxirida
    head = [entry for entry in chosen if data["items"][entry["id"]]["type"] != "code"]
    tail = [entry for entry in chosen if data["items"][entry["id"]]["type"] == "code"]
    rng.shuffle(head)
    return head + tail


# ---------------------------------------------------------------- brauzerga yuboriladigan kōriniş (javobsiz)
def _lines(value, lang):
    value = pick(value, lang)
    return list(value) if isinstance(value, list) else str(value).split("\n")


def _option_html(value, lang):
    value = pick(value, lang)
    if value == "!error":
        return html.escape(translate(lang, "exam_opt_error"))
    return inline(value)


def _task_html(text):
    return markdown.markdown(text, extensions=["fenced_code", "nl2br"])


def question_view(entry, lang):
    item = bank()["items"][entry["id"]]
    kind = item["type"]
    view = {"type": kind, "points": POINTS[kind]}
    if kind == "choice":
        options = item["options"].get(lang) or item["options"][DEFAULT_LANGUAGE]
        view["text"] = inline(item["text"].get(lang) or item["text"][DEFAULT_LANGUAGE])
        view["options"] = [inline(options[i]) for i in entry["perm"]]
    elif kind == "output":
        view["text"] = html.escape(translate(lang, "exam_q_output_scratch" if item["lang"] == "scratch" else "exam_q_output"))
        view["code"] = "\n".join(_lines(item["code"], lang))
        view["code_lang"] = item["lang"]
        view["options"] = [_option_html(item["options"][i], lang) for i in entry["perm"]]
        view["mono"] = item["lang"] != "scratch"
    elif kind == "bugline":
        view["text"] = html.escape(translate(lang, "exam_q_bugline"))
        view["goal"] = inline(pick(item["goal"], lang))
        view["lines"] = _lines(item["code"], lang)
        view["code_lang"] = item["lang"]
    else:
        view["title"] = html.escape(pick(item["title"], lang))
        view["task"] = _task_html(pick(item["task"], lang))
        view["starter"] = "\n".join(item["starter"])
        view["inputs"] = [test["input"] for test in item["tests"]]
    return view


# ---------------------------------------------------------------- baholaş
def _normalize_output(text):
    lines = [line.rstrip() for line in str(text).replace("\r\n", "\n").split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    while lines and not lines[0]:
        lines.pop(0)
    return "\n".join(lines)


def score_question(entry, answer):
    """Savol uçun tōplangan ball (0 … POINTS[tur])."""
    item = bank()["items"][entry["id"]]
    kind = item["type"]
    if kind in ("choice", "output"):
        if isinstance(answer, bool) or not isinstance(answer, int) or not 0 <= answer < len(entry["perm"]):
            return 0
        return POINTS[kind] if entry["perm"][answer] == item["answer"] else 0
    if kind == "bugline":
        return POINTS[kind] if isinstance(answer, int) and not isinstance(answer, bool) and answer == item["answer"] else 0
    tests = item["tests"]
    if not isinstance(answer, list) or len(answer) != len(tests):
        return 0
    passed = sum(
        1 for output, test in zip(answer, tests)
        if isinstance(output, str) and _normalize_output(output[:20000]) == _normalize_output(test["output"])
    )
    if passed == len(tests):
        return POINTS[kind]
    return POINTS[kind] / 2 if passed * 2 >= len(tests) else 0


def grade_attempt(entries, answers):
    """(ball, mavzular statistikasi {topic: [xato, jami]})."""
    points, topics = 0, {}
    for index, entry in enumerate(entries):
        answer = answers[index] if index < len(answers) else None
        got = score_question(entry, answer)
        points += got
        topic = bank()["items"][entry["id"]]["topic"]
        stat = topics.setdefault(topic, [0, 0])
        stat[1] += 1
        if got < POINTS[bank()["items"][entry["id"]]["type"]]:
            stat[0] += 1
    return points, topics


@lru_cache(maxsize=256)
def _grade_sections(grade, lang):
    for candidate in (lang, DEFAULT_LANGUAGE):
        path = CONTENT / candidate / "sinflar" / f"{grade}.md"
        if path.is_file():
            _body, toc = render_markdown(path.read_text(encoding="utf-8"), None, lang)
            return tuple((entry["id"], entry["title"]) for entry in toc)
    return ()


def topic_info(topic, lang):
    """Mavzu nomi va unga havola (dars yoki sinf sahifasining bōlimi)."""
    kind, _sep, rest = topic.partition(":")
    if kind == "lesson":
        lesson = current_app.config["YD_LESSONS"].get(rest)
        if lesson is None:
            return None
        number = f"{lesson['number']}. " if lesson.get("number") else ""
        url = url_for("lesson_page", lang=lang, chapter_id=lesson["chapter_id"], slug=lesson["slug"])
        return {"label": number + pick(lesson["title"], lang), "url": url}
    if kind == "grade":
        grade_text, _sep, section_text = rest.partition(":")
        grade, section = int(grade_text), int(section_text or 0)
        sections = _grade_sections(grade, lang)
        url = url_for("grade_page", lang=lang, number=grade)
        label = translate(lang, "grade_n", n=grade)
        if 0 <= section < len(sections):
            url += "#" + sections[section][0]
            label += " · " + sections[section][1]
        return {"label": label, "url": url}
    return None


def review_topics(topics, lang):
    weak = []
    for topic, (wrong, total) in topics.items():
        if not wrong:
            continue
        info = topic_info(topic, lang)
        if info:
            weak.append({**info, "wrong": wrong, "total": total})
    weak.sort(key=lambda item: (-item["wrong"] / item["total"], -item["wrong"], item["label"]))
    return weak


# ---------------------------------------------------------------- yordamçilar
def clean_name(value):
    text = security.clean_text(value, 60, multiline=False)  # HTML teglar va boşqaruv belgilarisiz
    letters = sum(1 for ch in text if ch.isalpha())
    return text if len(text) >= 3 and letters >= 2 else ""


def start_allowed(ip):
    limit, window = START_LIMIT
    moment = time.time()
    with _starts_lock:
        recent = [stamp for stamp in _starts.get(ip, []) if moment - stamp < window]
        if len(recent) >= limit:
            _starts[ip] = recent
            return False
        recent.append(moment)
        _starts[ip] = recent
        if len(_starts) > 5000:
            for key in [key for key, stamps in _starts.items() if all(moment - s >= window for s in stamps)]:
                del _starts[key]
    return True


def new_certificate_id(level):
    suffix = "".join(secrets.choice(CERT_ALPHABET) for _ in range(8))
    return f"YD-{LEVELS[level]['letter']}-{suffix}"


def public_base():
    """Sertifikat havolasi (QR-kod) uçun saytning taşqi manzili: SITE_URL yoki joriy sōrov manzili."""
    configured = current_app.config.get("SITE_URL")
    if configured:
        return configured.rstrip("/")
    return request.host_url.rstrip("/")


def verify_url(cert_id):
    return f"{public_base()}/sertifikat/{cert_id}"


def level_title(level, lang):
    return translate(lang, f"level_{level}")


def level_meta(level, lang):
    return translate(lang, f"level_{level}_meta")


def cert_dict(row, lang):
    issued = datetime.fromisoformat(row["issued_at"])
    return {
        "id": row["id"],
        "name": row["name"],
        "level": row["level"],
        "level_title": level_title(row["level"], lang),
        "level_meta": level_meta(row["level"], lang),
        "color": LEVELS[row["level"]]["color"],
        "points": _fmt_points(row["points"]),
        "max_points": row["max_points"],
        "percent": row["percent"],
        "date": issued.strftime("%d.%m.%Y"),
        "issued_at": row["issued_at"],
        "lang": row["lang"],
    }


def _fmt_points(value):
    value = float(value)
    return str(int(value)) if value.is_integer() else f"{value:.1f}"


def load_certificate(cert_id):
    cert_id = str(cert_id or "").strip().upper()
    if not CERT_RE.match(cert_id):
        return None
    return community.get_db().execute("SELECT * FROM certificates WHERE id = ?", (cert_id,)).fetchone()


def _attempt_payload(row, lang):
    entries = json.loads(row["questions"])
    return {
        "ok": True,
        "attempt": row["id"],
        "level": row["level"],
        "name": row["name"],
        "remaining": max(0, int(row["deadline"] - time.time())),
        "minutes": LEVELS[row["level"]]["minutes"],
        "questions": [question_view(entry, lang) for entry in entries],
    }


def _cleanup(db):
    if random.random() < 0.05:
        db.execute(
            "DELETE FROM exam_attempts WHERE deadline < ? AND id NOT IN (SELECT attempt_id FROM certificates)",
            (time.time() - 7 * 86400,),
        )


# ---------------------------------------------------------------- API
def api_start():
    data = community.payload()
    if data.get("website"):
        return community.error("bad_request")
    level = str(data.get("level", ""))
    lang = str(data.get("lang", DEFAULT_LANGUAGE))
    lang = lang if lang in LANGUAGES else DEFAULT_LANGUAGE
    if level not in LEVELS:
        return community.error("bad_level", 404)
    name = clean_name(data.get("name"))
    if not name:
        return community.error("bad_name")
    if not start_allowed(community.client_ip()):
        return community.error("too_many", 429)

    entries = build_attempt(level)
    attempt_id = secrets.token_urlsafe(18)
    moment = time.time()
    db = community.get_db()
    _cleanup(db)
    db.execute(
        "INSERT INTO exam_attempts (id, level, lang, name, questions, started_at, deadline, user_id) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (attempt_id, level, lang, name, json.dumps(entries), moment, moment + LEVELS[level]["minutes"] * 60,
         auth.current_user_id()),
    )
    db.commit()
    row = db.execute("SELECT * FROM exam_attempts WHERE id = ?", (attempt_id,)).fetchone()
    return jsonify(_attempt_payload(row, lang)), 201


def api_resume(attempt_id):
    if not ATTEMPT_RE.match(attempt_id):
        return community.error("bad_attempt", 404)
    lang = request.args.get("lang", DEFAULT_LANGUAGE)
    lang = lang if lang in LANGUAGES else DEFAULT_LANGUAGE
    row = community.get_db().execute("SELECT * FROM exam_attempts WHERE id = ?", (attempt_id,)).fetchone()
    if row is not None and row["ended_reason"]:
        return jsonify({"ok": False, "error": "aborted", "reason": row["ended_reason"]}), 410
    if row is None or row["finished"]:
        return community.error("finished", 410)
    if time.time() > row["deadline"] + GRACE_SECONDS:
        return community.error("expired", 410)
    return jsonify(_attempt_payload(row, lang))


def api_abort(attempt_id):
    """Qoidabuzarlik: uriniş darhol yopiladi, natija hisoblanmaydi va sertifikat berilmaydi."""
    if not ATTEMPT_RE.match(attempt_id):
        return community.error("bad_attempt", 404)
    reason = str(community.payload().get("reason", ""))
    reason = reason if reason in ABORT_REASONS else "leave"
    db = community.get_db()
    closed = db.execute(
        "UPDATE exam_attempts SET finished = 1, ended_reason = ? WHERE id = ? AND finished = 0", (reason, attempt_id)
    ).rowcount
    db.commit()
    return jsonify({"ok": True, "aborted": closed == 1, "reason": reason})


def api_submit(attempt_id):
    if not ATTEMPT_RE.match(attempt_id):
        return community.error("bad_attempt", 404)
    data = community.payload()
    answers = data.get("answers")
    if not isinstance(answers, list) or len(answers) > 100:
        return community.error("bad_answers")
    lang = str(data.get("lang", DEFAULT_LANGUAGE))
    lang = lang if lang in LANGUAGES else DEFAULT_LANGUAGE

    db = community.get_db()
    row = db.execute("SELECT * FROM exam_attempts WHERE id = ?", (attempt_id,)).fetchone()
    if row is None:
        return community.error("bad_attempt", 404)
    # Bir marta: parallel ikkinçi yuboriş ham rad etiladi
    claimed = db.execute("UPDATE exam_attempts SET finished = 1 WHERE id = ? AND finished = 0", (attempt_id,)).rowcount
    db.commit()
    if claimed != 1:
        return community.error("finished", 410)
    if time.time() > row["deadline"] + GRACE_SECONDS:
        return community.error("expired", 410)

    level = row["level"]
    entries = json.loads(row["questions"])
    points, topics = grade_attempt(entries, answers)
    total = max_points(level)
    percent = math.floor(points * 100 / total + 1e-9)
    passed = percent >= PASS_PERCENT
    result = {
        "ok": True,
        "passed": passed,
        "points": _fmt_points(points),
        "max_points": total,
        "percent": percent,
        "pass_percent": PASS_PERCENT,
        "topics": review_topics(topics, lang),
    }
    if passed:
        issued = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
        for _try in range(5):
            cert_id = new_certificate_id(level)
            if db.execute("SELECT 1 FROM certificates WHERE id = ?", (cert_id,)).fetchone() is None:
                break
        db.execute(
            "INSERT INTO certificates (id, attempt_id, name, level, points, max_points, percent, lang, issued_at, user_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (cert_id, attempt_id, row["name"], level, points, total, percent, row["lang"], issued, row["user_id"]),
        )
        db.commit()
        cert = db.execute("SELECT * FROM certificates WHERE id = ?", (cert_id,)).fetchone()
        result["certificate"] = {
            **cert_dict(cert, lang),
            "page": url_for("certificate_page", lang=lang, cert_id=cert_id),
            "image": url_for("certificate_svg", cert_id=cert_id, lang=lang),
            "verify": verify_url(cert_id),
        }
        community.send_telegram(
            "🏅 <b>Yangi sertifikat</b>\n"
            f"{community.esc(row['name'])} — {community.esc(level_title(level, 'uz'))}\n"
            f"Natija: {_fmt_points(points)} / {total} ({percent}%)\n"
            f"№ {cert_id}"
        )
    return jsonify(result)


# ---------------------------------------------------------------- sahifalar
def exam_js_strings(lang):
    keys = (
        "exam_q_of", "exam_prev", "exam_next", "exam_finish", "exam_confirm_finish", "exam_time_left",
        "exam_goal", "exam_run", "exam_input_used", "exam_output", "exam_checking", "exam_result_pass",
        "exam_result_fail", "exam_score", "exam_need", "exam_review_title", "exam_review_none", "exam_review_wrong",
        "exam_retry", "exam_cert_title", "exam_cert_open", "exam_download_png", "exam_download_pdf", "exam_expired",
        "exam_err_name", "exam_too_many", "exam_py_loading", "exam_py_failed", "exam_py_running", "exam_py_silent",
        "exam_py_timeout", "exam_reset_code", "exam_points", "exam_unanswered", "exam_type_choice", "exam_type_output",
        "exam_type_bugline", "exam_type_code", "exam_line", "exam_sending", "err_generic", "exam_finished_already",
        "exam_aborted_title", "exam_aborted_note", "exam_confirm_yes", "exam_confirm_no", "exam_copy_blocked",
        *(f"exam_aborted_{reason}" for reason in ABORT_REASONS),
    )
    return {key: translate(lang, key) for key in keys}


def levels_for_template():
    return [
        {"key": key, **info, "count": question_count(key), "max_points": max_points(key)}
        for key, info in LEVELS.items()
    ]


def init_app(app, current_lang):
    app.config.setdefault("SITE_URL", "")

    def exam_hub():
        return render_template("exam_hub.html", levels=levels_for_template(), pass_percent=PASS_PERCENT)

    def exam_page(level):
        if level not in LEVELS:
            abort(404)
        info = next(item for item in levels_for_template() if item["key"] == level)
        return render_template(
            "exam.html", level=info, pass_percent=PASS_PERCENT, exam_js=exam_js_strings(current_lang()),
        )

    def certificate_lookup():
        cert_id = request.args.get("id", "").strip().upper()
        if not cert_id:
            return redirect(url_for("exam_hub"))
        return redirect(url_for("certificate_page", cert_id=cert_id))

    def certificate_page(cert_id):
        row = load_certificate(cert_id)
        lang = current_lang()
        if row is None:
            return render_template("certificate.html", cert=None, cert_id=cert_id), 404
        if row["id"] != cert_id:
            return redirect(url_for("certificate_page", cert_id=row["id"]))
        return render_template(
            "certificate.html",
            cert=cert_dict(row, lang),
            cert_id=row["id"],
            verify=verify_url(row["id"]),
            image=url_for("certificate_svg", cert_id=row["id"], lang=lang),
        )

    def certificate_short(cert_id):
        """QR-koddagi qisqa havola: tanlangan til sahifasiga yōnaltiradi."""
        saved = request.cookies.get("yd-lang")
        lang = saved if saved in LANGUAGES else (request.accept_languages.best_match(list(LANGUAGES)) or DEFAULT_LANGUAGE)
        return redirect(url_for("certificate_page", lang=lang, cert_id=cert_id.strip().upper()))

    def certificate_svg(cert_id):
        row = load_certificate(cert_id)
        if row is None:
            abort(404)
        lang = request.args.get("lang") or row["lang"]
        lang = lang if lang in LANGUAGES else DEFAULT_LANGUAGE
        svg = certificate_svg_markup(cert_dict(row, lang), lang, verify_url(row["id"]))
        response = current_app.response_class(svg, mimetype="image/svg+xml")
        response.headers["Cache-Control"] = "public, max-age=86400"
        response.headers["Content-Security-Policy"] = "default-src 'none'; style-src 'unsafe-inline'"
        return response

    app.add_url_rule("/<lang>/imtihon/", "exam_hub", exam_hub)
    app.add_url_rule("/<lang>/imtihon/<level>/", "exam_page", exam_page)
    app.add_url_rule("/<lang>/sertifikat/", "certificate_lookup", certificate_lookup)
    app.add_url_rule("/<lang>/sertifikat/<cert_id>/", "certificate_page", certificate_page)
    app.add_url_rule("/sertifikat/<cert_id>", "certificate_short", certificate_short)
    app.add_url_rule("/sertifikat/<cert_id>/rasm.svg", "certificate_svg", certificate_svg)
    app.add_url_rule("/api/exam/start", "exam_start", api_start, methods=["POST"])
    app.add_url_rule("/api/exam/<attempt_id>", "exam_resume", api_resume)
    app.add_url_rule("/api/exam/<attempt_id>/submit", "exam_submit", api_submit, methods=["POST"])
    app.add_url_rule("/api/exam/<attempt_id>/abort", "exam_abort", api_abort, methods=["POST"])


# ---------------------------------------------------------------- sertifikat rasmi (SVG)
def qr_path(text):
    """QR-kod: SVG path (har bir qora modul — 1×1 kvadrat) va ōlçami."""
    import segno

    qr = segno.make(text, error="m")
    parts = []
    for y, row in enumerate(qr.matrix):
        x = 0
        while x < len(row):
            if row[x] & 1:
                start = x
                while x < len(row) and row[x] & 1:
                    x += 1
                parts.append(f"M{start} {y}h{x - start}v1h-{x - start}z")
            else:
                x += 1
    return "".join(parts), len(qr.matrix)


@lru_cache(maxsize=1)
def _logo_inner():
    """static/icons/icon.svg içi (sertifikatga joylaş uçun) va viewBox."""
    source = (STATIC / "icons" / "icon.svg").read_text(encoding="utf-8")
    view_box = re.search(r'viewBox="([^"]+)"', source).group(1)
    inner = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", source, flags=re.S)
    # id’lar sertifikat içidagi boşqa elementlar bilan toqnaşmasin
    inner = re.sub(r'id="([^"]+)"', r'id="logo-\1"', inner)
    inner = re.sub(r"url\(#([^)]+)\)", r"url(#logo-\1)", inner)
    inner = re.sub(r'href="#([^"]+)"', r'href="#logo-\1"', inner)
    return inner, view_box


def certificate_svg_markup(cert, lang, verify):
    esc = lambda value: html.escape(str(value), quote=True)  # noqa: E731
    t = lambda key, **values: esc(translate(lang, key, **values))  # noqa: E731
    color = cert["color"]
    width, height = 1123, 794
    name = cert["name"]
    name_size = max(30, min(54, int(1500 / max(len(name), 1))))
    path, size = qr_path(verify)
    qr_box = 132
    scale = qr_box / size
    logo, logo_box = _logo_inner()
    sans = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
    serif = "Georgia, 'Times New Roman', serif"
    level_line = f"{translate(lang, 'level_' + cert['level'])} ({translate(lang, 'level_' + cert['level'] + '_meta')})"
    body = translate(lang, "cert_svg_body", level=level_line)
    short_verify = verify.split("://", 1)[-1]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{t('cert_title')} {esc(cert['id'])}">
  <defs>
    <linearGradient id="band" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{color}"/><stop offset="1" stop-color="#14b8a6"/></linearGradient>
    <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.3" fill="{color}" fill-opacity=".10"/></pattern>
  </defs>
  <rect width="{width}" height="{height}" fill="#fffdf8"/>
  <rect width="{width}" height="{height}" fill="url(#dots)"/>
  <rect x="22" y="22" width="{width - 44}" height="{height - 44}" rx="18" fill="none" stroke="url(#band)" stroke-width="8"/>
  <rect x="40" y="40" width="{width - 80}" height="{height - 80}" rx="10" fill="none" stroke="{color}" stroke-opacity=".35" stroke-width="1.5"/>
  <svg x="{width / 2 - 36}" y="66" width="72" height="72" viewBox="{logo_box}">{logo}</svg>
  <text x="{width / 2}" y="164" text-anchor="middle" font-family="{sans}" font-size="17" font-weight="700" fill="#4b5170" letter-spacing="3">{esc(translate(lang, 'site_name').upper())}</text>
  <text x="{width / 2}" y="236" text-anchor="middle" font-family="{serif}" font-size="58" font-weight="700" fill="#1f2340" letter-spacing="10">{t('cert_svg_heading')}</text>
  <text x="{width / 2}" y="290" text-anchor="middle" font-family="{sans}" font-size="20" fill="#5b6180">{t('cert_svg_given')}</text>
  <text x="{width / 2}" y="{360 + name_size * 0.15:.0f}" text-anchor="middle" font-family="{serif}" font-size="{name_size}" font-weight="700" fill="{color}">{esc(name)}</text>
  <line x1="{width / 2 - 260}" y1="392" x2="{width / 2 + 260}" y2="392" stroke="{color}" stroke-opacity=".45" stroke-width="1.5"/>
  <text x="{width / 2}" y="438" text-anchor="middle" font-family="{sans}" font-size="20" fill="#2c3150">{esc(body)}</text>
  <text x="{width / 2}" y="482" text-anchor="middle" font-family="{sans}" font-size="22" font-weight="700" fill="#1f2340">{t('cert_svg_score', points=cert['points'], max=cert['max_points'], percent=cert['percent'])}</text>
  <g font-family="{sans}" fill="#2c3150">
    <text x="96" y="616" font-size="15" fill="#6b7290">{t('cert_date')}</text>
    <text x="96" y="642" font-size="21" font-weight="700">{esc(cert['date'])}</text>
    <text x="96" y="682" font-size="15" fill="#6b7290">{t('cert_number')}</text>
    <text x="96" y="708" font-size="21" font-weight="700" font-family="Consolas, 'Courier New', monospace">{esc(cert['id'])}</text>
  </g>
  <g transform="translate({width / 2}, 640)">
    <circle r="62" fill="{color}" fill-opacity=".08" stroke="{color}" stroke-width="2.5"/>
    <circle r="52" fill="none" stroke="{color}" stroke-opacity=".5" stroke-dasharray="3 4"/>
    <text y="-6" text-anchor="middle" font-family="{sans}" font-size="30" font-weight="800" fill="{color}">{cert['percent']}%</text>
    <text y="20" text-anchor="middle" font-family="{sans}" font-size="12" font-weight="700" fill="{color}" letter-spacing="1">{esc(translate(lang, 'level_' + cert['level'] + '_short').upper())}</text>
  </g>
  <rect x="{width - 96 - qr_box - 12}" y="{596 - qr_box + 60}" width="{qr_box + 24}" height="{qr_box + 24}" rx="10" fill="#fff" stroke="#e3e6f0"/>
  <g transform="translate({width - 96 - qr_box}, {608 - qr_box + 60}) scale({scale:.4f})"><path d="{path}" fill="#1f2340"/></g>
  <text x="{width - 96 - qr_box / 2}" y="{596 + 60 + 44}" text-anchor="middle" font-family="{sans}" font-size="12.5" fill="#6b7290">{t('cert_svg_verify')}</text>
  <text x="{width - 96 - qr_box / 2}" y="{596 + 60 + 62}" text-anchor="middle" font-family="{sans}" font-size="11.5" fill="#4b5170">{esc(short_verify)}</text>
</svg>"""
