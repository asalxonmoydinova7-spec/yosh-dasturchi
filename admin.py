"""Admin paneli: /admin/ — saytdagi barça ma’lumotlarni kōriş va boşqariş.

Kiriş: alohida login va parol (Telegram/Google’dan mustaqil). Parolning ōzi saqlanmaydi — faqat xeşi
(werkzeug scrypt) ADMIN_PASSWORD_HASH muhit ōzgaruvçisida. Xeş yaratiş: python tools/admin_password.py
Sozlanmagan bōlsa, panel umuman yōq (/admin/ — 404).

Imkoniyatlar:
    /admin/                      — umumiy statistika va oxirgi kiriş-çiqişlar
    /admin/users                 — foydalanuvçilar (ism, Telegram @username, kiriş soni, oxirgi faollik), CSV
    /admin/users/<id>            — kiriş-çiqiş tarixi, natijalari, sertifikatlari; bloklaş, natijani tozalaş, ōçiriş
    /admin/events                — kiriş-çiqiş jurnali (login, logout, expired, blocked)
    /admin/reviews               — fikrlar: yaşiriş / kōrsatiş / ōçiriş
    /admin/messages              — aloqa xabarlari: ōçiriş
    /admin/certificates          — sertifikatlar: ōçiriş (tekşiriş sahifasi “topilmadi” deydi)
    /admin/attempts              — imtihon urinişlari: ōçiriş
    /admin/log                   — adminning barça amallari (audit)
    /admin/survey                — sōrovnoma javoblari: xulosa (rol, tuşunarlilik, yoqqan bōlim, tavsiya), izohlar, ōçiriş, CSV
    /admin/sources               — manbalar (?from=…): taşriflar, yangi akkauntlar, sōrovnomalar; havola yaratiş
    /admin/online                — “hozir saytda” bloki (bosh sahifa uni har 30 soniyada yangilaydi)

Bosh sahifada: 30 kunlik faollik grafigi (kirişlar va yangi foydalanuvçilar), Telegram/Google ulushi,
ōquv statistikasi (eng kōp tugatilgan va kōrilgan darslar, ōyinlar, imtihon natijalari). Menyuda — admin
oxirgi marta kōrganidan beri kelgan yangi fikr, xabar, foydalanuvçi va sertifikatlar soni (admin_seen).

Himoya: CSRF (har bir forma), login sahifasiga IP bōyiça limit (security.RATE_RULES) va 15 daqiqada
10 ta xato urinişdan keyin vaqtinçalik bloklaş, sessiya ADMIN_IDLE_MINUTES harakatsizlikda va 8 soatdan
keyin tugaydi, parol almaştirilsa barça admin sessiyalari bekor bōladi, sahifalar keşlanmaydi va
qidiruvga çiqmaydi, har bir amal admin_log jadvaliga yoziladi, kirişlar haqida Telegram’ga xabar.
"""

import csv
import hashlib
import hmac
import io
import json
import math
import threading
import time
from collections import Counter
from datetime import datetime, timedelta, timezone

from flask import (
    Blueprint, Response, abort, current_app, flash, redirect, render_template, request, session, url_for,
)
from werkzeug.security import check_password_hash

import auth
import community
import config
import security
from games import GAMES_BY_SLUG

bp = Blueprint("admin", __name__, url_prefix="/admin")

PAGE_SIZE = 50
LOCAL_TZ = timezone(timedelta(hours=5))  # Toşkent vaqti (UTC+5)
FAIL_LIMIT, FAIL_WINDOW = 10, 15 * 60
EVENT_NAMES = {
    "login": "Kirdi", "logout": "Çiqdi", "expired": "Sessiya tugadi (harakatsizlik)", "blocked": "Bloklangan — kiritilmadi",
}
_fail_lock = threading.Lock()
_failures = {}  # ip → [vaqtlar]


# ---------------------------------------------------------------- sozlama va sessiya
def enabled():
    return bool(current_app.config.get("ADMIN_USERNAME") and current_app.config.get("ADMIN_PASSWORD_HASH"))


def _fingerprint():
    """Parol xeşining izi: parol almaştirilsa, eski admin sessiyalari avtomatik bekor bōladi."""
    return hashlib.sha256(current_app.config["ADMIN_PASSWORD_HASH"].encode()).hexdigest()[:16]


def current_admin():
    data = session.get("admin")
    if not isinstance(data, dict) or not enabled():
        return None
    now = time.time()
    idle = current_app.config.get("ADMIN_IDLE_MINUTES", config.ADMIN_IDLE_MINUTES) * 60
    if (
        data.get("u") != current_app.config["ADMIN_USERNAME"]
        or data.get("h") != _fingerprint()
        or now - float(data.get("t", 0)) > config.ADMIN_MAX_HOURS * 3600
        or now - float(data.get("s", 0)) > idle
    ):
        session.pop("admin", None)
        return None
    if now - float(data.get("s", 0)) > 30:
        session["admin"] = {**data, "s": int(now)}
    return data["u"]


def remember_owner(user_id):
    """Admin şu foydalanuvçi akkauntida ham kirgan — boşqa qurilma/brauzerlarda ham saytda “🛡 Admin” tugmasi kōrinsin.
    Panelga kiriş uçun parol baribir sōraladi (admin sessiyasi har brauzerda alohida)."""
    if not isinstance(user_id, int):
        return
    db = community.get_db()
    db.execute(
        "INSERT INTO admin_seen (section, mark) VALUES (?, ?) ON CONFLICT(section) DO UPDATE SET mark = excluded.mark",
        (f"owner:{user_id}", community.now_iso()),
    )
    db.commit()


def is_owner(user_id):
    if not isinstance(user_id, int):
        return False
    row = community.get_db().execute("SELECT 1 FROM admin_seen WHERE section = ?", (f"owner:{user_id}",)).fetchone()
    return row is not None


def log_action(action, target="", details=""):
    db = community.get_db()
    db.execute(
        "INSERT INTO admin_log (admin, action, target, details, ip, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (session.get("admin", {}).get("u", "?") if isinstance(session.get("admin"), dict) else "?",
         action, str(target)[:200], str(details)[:500], community.client_ip(), community.now_iso()),
    )
    db.commit()


def _too_many_failures(ip):
    now = time.time()
    with _fail_lock:
        recent = [moment for moment in _failures.get(ip, []) if now - moment < FAIL_WINDOW]
        _failures[ip] = recent
        return len(recent) >= FAIL_LIMIT


def _remember_failure(ip):
    with _fail_lock:
        _failures.setdefault(ip, []).append(time.time())


@bp.before_request
def _guard():
    if not enabled():
        abort(404)
    if request.endpoint in ("admin.login", "admin.static"):
        return None
    if current_admin() is None:
        return redirect(url_for("admin.login", next=request.path))
    return None


# bōlim → (yangi yozuvlarni sanaş, eng oxirgi belgi). Belgi — id yoki vaqt (ISO qator)
SEEN_SECTIONS = {
    "reviews": ("SELECT COUNT(*) FROM reviews WHERE id > ?", "SELECT MAX(id) FROM reviews", int),
    "messages": ("SELECT COUNT(*) FROM messages WHERE id > ?", "SELECT MAX(id) FROM messages", int),
    "users": ("SELECT COUNT(*) FROM users WHERE id > ?", "SELECT MAX(id) FROM users", int),
    "certificates": ("SELECT COUNT(*) FROM certificates WHERE issued_at > ?", "SELECT MAX(issued_at) FROM certificates", str),
    "survey": ("SELECT COUNT(*) FROM survey_responses WHERE id > ?", "SELECT MAX(id) FROM survey_responses", int),
}


def _seen_marks(db):
    return {row["section"]: row["mark"] for row in db.execute("SELECT section, mark FROM admin_seen").fetchall()}


def _mark_seen(section):
    """Admin bōlimni oçdi — undagi hozirgi yozuvlar “kōrilgan” hisoblanadi."""
    db = community.get_db()
    latest = db.execute(SEEN_SECTIONS[section][1]).fetchone()[0]
    if latest is None:
        return
    db.execute(
        "INSERT INTO admin_seen (section, mark) VALUES (?, ?) ON CONFLICT(section) DO UPDATE SET mark = excluded.mark",
        (section, str(latest)),
    )
    db.commit()


@bp.app_context_processor
def _admin_badges():
    if request.blueprint != "admin" or current_admin() is None:
        return {}
    db = community.get_db()
    marks, badges = _seen_marks(db), {}
    for section, (count_sql, _latest, kind) in SEEN_SECTIONS.items():
        mark = marks.get(section)
        try:
            value = kind(mark) if mark is not None else (0 if kind is int else "")
        except ValueError:
            value = 0 if kind is int else ""
        badges[section] = db.execute(count_sql, (value,)).fetchone()[0]
    return {"badges": badges}


@bp.after_request
def _no_cache(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Robots-Tag"] = "noindex, nofollow"
    return response


# ---------------------------------------------------------------- yordamçilar
def _page():
    try:
        return max(1, int(request.args.get("page", 1)))
    except ValueError:
        return 1


def _paged(sql, params, count_sql):
    db = community.get_db()
    page = _page()
    total = db.execute(count_sql, params).fetchone()[0]
    rows = db.execute(f"{sql} LIMIT ? OFFSET ?", (*params, PAGE_SIZE, (page - 1) * PAGE_SIZE)).fetchall()
    return rows, {"page": page, "pages": max(1, -(-total // PAGE_SIZE)), "total": total}


def _iso_ago(**delta):
    return (datetime.now(timezone.utc) - timedelta(**delta)).replace(microsecond=0).isoformat()


def _like(text):
    return "%" + text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_").lower() + "%"


@bp.app_template_filter("admintime")
def admintime(value):
    """ISO (UTC) yoki unix vaqt → Toşkent vaqti “14.12.2026 09:41”."""
    if value in (None, ""):
        return "—"
    try:
        if isinstance(value, (int, float)):
            moment = datetime.fromtimestamp(float(value), timezone.utc)
        else:
            moment = datetime.fromisoformat(str(value))
            if moment.tzinfo is None:
                moment = moment.replace(tzinfo=timezone.utc)
        return moment.astimezone(LOCAL_TZ).strftime("%d.%m.%Y %H:%M")
    except (ValueError, OSError, OverflowError):
        return str(value)


def _progress_summary(raw):
    try:
        data = json.loads(raw or "{}")
    except ValueError:
        return {"done": 0, "stars": 0}
    stars = sum(
        int(value) for levels in (data.get("stars") or {}).values() if isinstance(levels, list)
        for value in levels if isinstance(value, (int, float))
    )
    return {"done": len(data.get("done") or []), "stars": stars, "last": (data.get("last") or {}).get("path", "")}


def _safe_admin_path(value, default):
    """Faqat admin panelining ōzidagi manzil (oçiq yōnaltirişga qarşi)."""
    value = auth.safe_next(value, "")
    return value if value == "/admin" or value.startswith(("/admin/", "/admin?")) else default


def _back(default):
    return redirect(_safe_admin_path(request.form.get("back"), default))


# ---------------------------------------------------------------- kiriş
@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_admin():
        return redirect(url_for("admin.dashboard"))
    error = {
        "expired": "Sahifa eskirgan edi (brauzer qayta oçilgan bōlişi mumkin). Login va parolni qayta kiriting.",
        "wait": "Juda kōp uriniş. 1 daqiqadan keyin qayta urinib kōring.",
    }.get(request.args.get("why", ""), "")
    if request.method == "POST":
        ip = community.client_ip()
        if _too_many_failures(ip):
            error = "Juda kōp notōḡri uriniş. 15 daqiqadan keyin qayta urinib kōring."
        else:
            # Telefonda klaviatura qōşgan bōş joy va katta harf login’ni “notōḡri” qilib qōymasin
            username = request.form.get("username", "")[:100].strip()
            password = request.form.get("password", "")[:200]
            # Ikkala tekşiruv ham doim bajariladi — javob vaqti login tōḡri/notōḡriligini oçib bermasin
            name_ok = hmac.compare_digest(username.lower().encode(),
                                          current_app.config["ADMIN_USERNAME"].strip().lower().encode())
            pass_ok = check_password_hash(current_app.config["ADMIN_PASSWORD_HASH"], password)
            if name_ok and pass_ok:
                security.rotate_csrf()
                now = int(time.time())
                session["admin"] = {"u": current_app.config["ADMIN_USERNAME"], "h": _fingerprint(), "t": now, "s": now}
                remember_owner(session.get("uid"))
                log_action("login")
                community.send_telegram(f"🔐 Admin paneliga kirildi\nIP: {community.esc(ip)}")
                return redirect(_safe_admin_path(request.args.get("next"), url_for("admin.dashboard")))
            _remember_failure(ip)
            db = community.get_db()
            db.execute(
                "INSERT INTO admin_log (admin, action, target, details, ip, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                ("?", "login_failed", username[:60], "", ip, community.now_iso()),
            )
            db.commit()
            error = "Login yoki parol notōḡri."
    username = request.form.get("username", "")[:100].strip() if request.method == "POST" else ""
    return render_template("admin/login.html", error=error, username=username), (401 if error and request.method == "POST" else 200)


@bp.post("/logout")
def logout():
    log_action("logout")
    session.pop("admin", None)
    return redirect(url_for("admin.login"))


# ---------------------------------------------------------------- umumiy
@bp.get("/")
def dashboard():
    db = community.get_db()
    one = lambda sql, *p: db.execute(sql, p).fetchone()[0]  # noqa: E731
    today = datetime.now(LOCAL_TZ).replace(hour=0, minute=0, second=0, microsecond=0).astimezone(timezone.utc)
    today_iso = today.replace(microsecond=0).isoformat()
    stats = {
        "users": one("SELECT COUNT(*) FROM users"),
        "telegram": one("SELECT COUNT(*) FROM users WHERE auth_provider = 'telegram'"),
        "google": one("SELECT COUNT(*) FROM users WHERE auth_provider = 'google'"),
        "blocked": one("SELECT COUNT(*) FROM users WHERE blocked = 1"),
        "online": one("SELECT COUNT(*) FROM users WHERE last_seen_at >= ?", _iso_ago(minutes=5)),
        "today": one("SELECT COUNT(*) FROM users WHERE last_seen_at >= ?", today_iso),
        "new_week": one("SELECT COUNT(*) FROM users WHERE created_at >= ?", _iso_ago(days=7)),
        "logins_today": one("SELECT COUNT(*) FROM login_events WHERE event = 'login' AND created_at >= ?", today_iso),
        "reviews": one("SELECT COUNT(*) FROM reviews"),
        "reviews_hidden": one("SELECT COUNT(*) FROM reviews WHERE hidden = 1"),
        "messages": one("SELECT COUNT(*) FROM messages"),
        "attempts": one("SELECT COUNT(*) FROM exam_attempts"),
        "certificates": one("SELECT COUNT(*) FROM certificates"),
        "survey": one("SELECT COUNT(*) FROM survey_responses"),
        "survey_avg": db.execute("SELECT AVG(clarity) FROM survey_responses").fetchone()[0],
        "sources": one("SELECT COUNT(DISTINCT source) FROM source_visits"),
    }
    events = db.execute(
        "SELECT e.event, e.provider, e.created_at, e.user_id, u.full_name, u.username, u.auth_provider "
        "FROM login_events e LEFT JOIN users u ON u.id = e.user_id ORDER BY e.id DESC LIMIT 15"
    ).fetchall()
    return render_template(
        "admin/dashboard.html", stats=stats, events=events, event_names=EVENT_NAMES,
        activity=_activity(db), providers=_provider_split(stats), learning=_learning(db), exam=_exam_stats(db),
        **_online(db),
    )


@bp.get("/online")
def online():
    """“Hozir saytda” bloki — bosh sahifa uni har 30 soniyada yangilaydi."""
    return render_template("admin/_online.html", **_online(community.get_db()))


# ---------------------------------------------------------------- grafiklar va statistika
ACTIVITY_DAYS = 30
CHART = {"w": 1000, "h": 250, "left": 34, "right": 96, "top": 16, "bottom": 28}


def _local_date(value):
    try:
        moment = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.astimezone(LOCAL_TZ).date()


def _nice_max(value):
    """Ōq uçun “yumaloq” yuqori çegara: 4, 5, 10, 20, 50, 100…"""
    if value <= 4:
        return 4
    power = 10 ** math.floor(math.log10(value))
    for step in (1, 2, 2.5, 5, 10):
        if value <= step * power:
            return int(step * power)
    return int(10 * power)


def _activity(db):
    """30 kunlik faollik: har kuni nechta kiriş va nechta yangi foydalanuvçi (Toşkent vaqti bōyiça)."""
    today = datetime.now(LOCAL_TZ).date()
    days = [today - timedelta(days=offset) for offset in range(ACTIVITY_DAYS - 1, -1, -1)]
    since = _iso_ago(days=ACTIVITY_DAYS + 1)
    series = {}
    for key, sql in (
        ("logins", "SELECT created_at FROM login_events WHERE event = 'login' AND created_at >= ?"),
        ("new_users", "SELECT created_at FROM users WHERE created_at >= ?"),
    ):
        counts = Counter(_local_date(row[0]) for row in db.execute(sql, (since,)).fetchall())
        series[key] = [counts.get(day, 0) for day in days]

    c = CHART
    plot_w, plot_h = c["w"] - c["left"] - c["right"], c["h"] - c["top"] - c["bottom"]
    top = _nice_max(max(series["logins"] + series["new_users"] + [0]))
    step = plot_w / (len(days) - 1)
    x = lambda i: round(c["left"] + i * step, 1)  # noqa: E731
    y = lambda v: round(c["top"] + plot_h - v / top * plot_h, 1)  # noqa: E731
    lines = []
    for key, label in (("logins", "Kirişlar"), ("new_users", "Yangi foydalanuvçilar")):
        values = series[key]
        lines.append({
            "key": key, "label": label, "total": sum(values),
            "points": " ".join(f"{x(i)},{y(v)}" for i, v in enumerate(values)),
            "end_x": x(len(values) - 1), "end_y": y(values[-1]), "last": values[-1],
        })
    # Oxirgi qiymat yorliqlari bir-birining ustiga tuşmasin
    if abs(lines[0]["end_y"] - lines[1]["end_y"]) < 14:
        upper, lower = sorted(lines, key=lambda line: line["end_y"])
        upper["label_y"], lower["label_y"] = upper["end_y"] - 7, lower["end_y"] + 7
    for line in lines:
        line.setdefault("label_y", line["end_y"])
    ticks = [{"value": value, "y": y(value)} for value in (0, top // 2, top)]
    columns = [
        {"x": round(x(i) - step / 2, 1), "cx": x(i), "date": day.strftime("%d.%m"),
         "logins": series["logins"][i], "new_users": series["new_users"][i]}
        for i, day in enumerate(days)
    ]
    # Sana yorliqlari oxiridan har 7 kunda: “bugun”, keyin bir hafta oldin… (ustma-ust tuşmaydi)
    labels = [{"x": x(i), "text": "bugun" if i == len(days) - 1 else days[i].strftime("%d.%m")}
              for i in range(len(days) - 1, -1, -7)]
    return {"chart": c, "lines": lines, "ticks": ticks, "columns": columns, "labels": labels,
            "step": round(step, 1), "plot_bottom": c["top"] + plot_h, "plot_right": c["w"] - c["right"],
            "total": sum(series["logins"]) + sum(series["new_users"])}


def _provider_split(stats):
    total = stats["telegram"] + stats["google"]
    parts = []
    for key, label in (("telegram", "Telegram"), ("google", "Google")):
        share = round(stats[key] * 100 / total) if total else 0
        parts.append({"key": key, "label": label, "count": stats[key], "share": share})
    if total and sum(part["share"] for part in parts) != 100:
        parts[-1]["share"] = 100 - parts[0]["share"]
    return {"total": total, "parts": parts}


def _bars(pairs, limit=8):
    pairs = [(label, count) for label, count in pairs if count][:limit]
    top = max((count for _label, count in pairs), default=0)
    return [{"label": label, "count": count, "width": round(count * 100 / top, 1) if top else 0}
            for label, count in pairs]


def _lesson_title(key):
    lesson = current_app.config.get("YD_LESSONS", {}).get(key)
    if not lesson:
        return key
    return f"{lesson.get('number') or ''} {lesson['title'].get('uz') or key}".strip()


def _learning(db):
    """Ōquv statistikasi: user_progress (tugatilgan darslar, ōyin yulduzlari) va views jadvallaridan."""
    done, players, stars = Counter(), Counter(), Counter()
    learners = 0
    for (raw,) in db.execute("SELECT data FROM user_progress LIMIT 20000").fetchall():
        try:
            data = json.loads(raw or "{}")
        except ValueError:
            continue
        lessons = [key for key in (data.get("done") or []) if isinstance(key, str)]
        games = data.get("stars") if isinstance(data.get("stars"), dict) else {}
        if lessons or games:
            learners += 1
        done.update(set(lessons))
        for slug, levels in games.items():
            if slug in GAMES_BY_SLUG and isinstance(levels, list):
                players[slug] += 1
                stars[slug] += sum(int(v) for v in levels if isinstance(v, (int, float)))
    views = db.execute("SELECT lesson_key, count FROM views ORDER BY count DESC LIMIT 8").fetchall()
    return {
        "learners": learners,
        "lessons_done": sum(done.values()),
        "top_done": _bars((_lesson_title(key), count) for key, count in done.most_common(8)),
        "top_viewed": _bars((_lesson_title(row[0]), row[1]) for row in views),
        "games": _bars(
            (GAMES_BY_SLUG[slug]["title"]["uz"] + f" · ⭐ {stars[slug]}", count)
            for slug, count in players.most_common(8)
        ),
    }


def _level_name(level):
    import exam  # faqat nom va belgi uçun
    info = exam.LEVELS.get(level) or {}
    return f"{info.get('icon', '')} {str(level).capitalize()}".strip()


def _exam_stats(db):
    one = lambda sql: db.execute(sql).fetchone()[0]  # noqa: E731
    finished = one("SELECT COUNT(*) FROM exam_attempts WHERE finished = 1")
    certificates = one("SELECT COUNT(*) FROM certificates")
    average = one("SELECT AVG(percent) FROM certificates")
    levels = db.execute("SELECT level, COUNT(*) AS n FROM certificates GROUP BY level ORDER BY n DESC").fetchall()
    return {
        "attempts": one("SELECT COUNT(*) FROM exam_attempts"),
        "finished": finished,
        "certificates": certificates,
        "average": round(float(average)) if average is not None else None,
        "pass_rate": round(certificates * 100 / finished) if finished else None,
        "levels": _bars((_level_name(row[0]), row[1]) for row in levels),
    }


def _online(db):
    users = db.execute(
        "SELECT id, full_name, username, avatar_url, auth_provider, last_seen_at FROM users "
        "WHERE last_seen_at >= ? ORDER BY last_seen_at DESC LIMIT 24", (_iso_ago(minutes=5),),
    ).fetchall()
    return {"online_users": users, "online_visitors": community.online_count(db)}


# ---------------------------------------------------------------- foydalanuvçilar
USER_COLUMNS = (
    "u.id, u.auth_provider, u.provider_id, u.full_name, u.username, u.avatar_url, u.created_at, "
    "u.last_login_at, u.last_seen_at, u.blocked, u.source, "
    "(SELECT COUNT(*) FROM login_events e WHERE e.user_id = u.id AND e.event = 'login') AS logins"
)


def _user_filter():
    q = request.args.get("q", "").strip()[:100]
    provider = request.args.get("provider", "")
    where, params = ["1 = 1"], []
    if q:
        where.append("(LOWER(u.full_name) LIKE ? ESCAPE '\\' OR LOWER(u.username) LIKE ? ESCAPE '\\')")
        params += [_like(q), _like(q)]
    if provider in ("telegram", "google"):
        where.append("u.auth_provider = ?")
        params.append(provider)
    if request.args.get("blocked") == "1":
        where.append("u.blocked = 1")
    if request.args.get("source"):
        where.append("u.source = ?")
        params.append(request.args["source"][:40])
    return " AND ".join(where), params, q, provider


@bp.get("/users")
def users():
    where, params, q, provider = _user_filter()
    rows, pager = _paged(
        f"SELECT {USER_COLUMNS} FROM users u WHERE {where} ORDER BY u.last_seen_at DESC, u.id DESC",
        params, f"SELECT COUNT(*) FROM users u WHERE {where}",
    )
    online_since = _iso_ago(minutes=5)
    _mark_seen("users")
    return render_template("admin/users.html", rows=rows, pager=pager, q=q, provider=provider,
                           online_since=online_since)


def _csv_cell(value):
    """CSV injection’ga qarşi: Excel formula deb tuşunmasligi uçun."""
    text = "" if value is None else str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


@bp.get("/users.csv")
def users_csv():
    where, params, _q, _p = _user_filter()
    rows = community.get_db().execute(
        f"SELECT {USER_COLUMNS} FROM users u WHERE {where} ORDER BY u.id", params
    ).fetchall()
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["ID", "Ism", "Telegram username", "Usul", "Ro‘yxatdan o‘tgan", "Oxirgi kirish",
                     "Oxirgi faollik", "Kirişlar soni", "Bloklangan"])
    for row in rows:
        writer.writerow([_csv_cell(v) for v in (
            row["id"], row["full_name"], row["username"], row["auth_provider"], admintime(row["created_at"]),
            admintime(row["last_login_at"]), admintime(row["last_seen_at"]), row["logins"],
            "ha" if row["blocked"] else "yōq",
        )])
    log_action("export_users", details=f"{len(rows)} ta")
    return Response("﻿" + out.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=foydalanuvchilar.csv"})


def _user_or_404(user_id):
    row = community.get_db().execute(f"SELECT {USER_COLUMNS} FROM users u WHERE u.id = ?", (user_id,)).fetchone()
    if row is None:
        abort(404)
    return row


@bp.get("/users/<int:user_id>")
def user_detail(user_id):
    user = _user_or_404(user_id)
    db = community.get_db()
    events = db.execute(
        "SELECT event, provider, created_at FROM login_events WHERE user_id = ? ORDER BY id DESC LIMIT 200",
        (user_id,),
    ).fetchall()
    progress = db.execute("SELECT data, updated_at FROM user_progress WHERE user_id = ?", (user_id,)).fetchone()
    certificates = db.execute(
        "SELECT id, name, level, percent, issued_at FROM certificates WHERE user_id = ? ORDER BY issued_at DESC",
        (user_id,),
    ).fetchall()
    attempts = db.execute(
        "SELECT id, level, name, started_at, finished, ended_reason FROM exam_attempts WHERE user_id = ? "
        "ORDER BY started_at DESC LIMIT 50", (user_id,),
    ).fetchall()
    return render_template(
        "admin/user.html", user=user, events=events, event_names=EVENT_NAMES,
        progress=_progress_summary(progress["data"]) if progress else None,
        progress_at=progress["updated_at"] if progress else None,
        certificates=certificates, attempts=attempts, owner=is_owner(user_id),
    )


@bp.post("/users/<int:user_id>/<action>")
def user_action(user_id, action):
    user = _user_or_404(user_id)
    db = community.get_db()
    label = f"#{user_id} {user['full_name']} {user['username']}".strip()
    if action == "block":
        db.execute("UPDATE users SET blocked = 1 WHERE id = ?", (user_id,))
        flash(f"{user['full_name']} bloklandi — endi saytga kira olmaydi.")
    elif action == "unblock":
        db.execute("UPDATE users SET blocked = 0 WHERE id = ?", (user_id,))
        flash(f"{user['full_name']} blokdan çiqarildi.")
    elif action == "owner-off":
        db.execute("DELETE FROM admin_seen WHERE section = ?", (f"owner:{user_id}",))
        flash("Bu akkauntda saytdagi “🛡 Admin” tugmasi endi kōrinmaydi.")
    elif action == "reset-progress":
        db.execute("DELETE FROM user_progress WHERE user_id = ?", (user_id,))
        flash("Ōquv natijalari (darslar, yulduzlar) tozalandi.")
    elif action == "delete":
        db.execute("DELETE FROM user_progress WHERE user_id = ?", (user_id,))
        db.execute("DELETE FROM login_events WHERE user_id = ?", (user_id,))
        # Sertifikat va urinişlar ōçmaydi (alohida boşqariladi), faqat akkauntdan uziladi
        db.execute("UPDATE certificates SET user_id = NULL WHERE user_id = ?", (user_id,))
        db.execute("UPDATE exam_attempts SET user_id = NULL WHERE user_id = ?", (user_id,))
        db.execute("DELETE FROM users WHERE id = ?", (user_id,))
        db.commit()
        log_action("user_delete", label)
        flash(f"Akkaunt ōçirildi: {user['full_name']}.")
        return redirect(url_for("admin.users"))
    else:
        abort(404)
    db.commit()
    log_action(f"user_{action.replace('-', '_')}", label)
    return redirect(url_for("admin.user_detail", user_id=user_id))


# ---------------------------------------------------------------- kiriş-çiqiş jurnali
@bp.get("/events")
def events():
    event = request.args.get("event", "")
    where, params = "1 = 1", []
    if event in EVENT_NAMES:
        where, params = "e.event = ?", [event]
    rows, pager = _paged(
        "SELECT e.id, e.event, e.provider, e.created_at, e.user_id, u.full_name, u.username, u.auth_provider "
        f"FROM login_events e LEFT JOIN users u ON u.id = e.user_id WHERE {where} ORDER BY e.id DESC",
        params, f"SELECT COUNT(*) FROM login_events e WHERE {where}",
    )
    return render_template("admin/events.html", rows=rows, pager=pager, event=event, event_names=EVENT_NAMES)


# ---------------------------------------------------------------- fikrlar, xabarlar
@bp.get("/reviews")
def reviews():
    status = request.args.get("status", "")
    where = {"hidden": "hidden = 1", "visible": "hidden = 0"}.get(status, "1 = 1")
    rows, pager = _paged(f"SELECT * FROM reviews WHERE {where} ORDER BY id DESC", (),
                         f"SELECT COUNT(*) FROM reviews WHERE {where}")
    _mark_seen("reviews")
    return render_template("admin/reviews.html", rows=rows, pager=pager, status=status)


@bp.post("/reviews/<int:review_id>/<action>")
def review_action(review_id, action):
    db = community.get_db()
    row = db.execute("SELECT id, name, text FROM reviews WHERE id = ?", (review_id,)).fetchone()
    if row is None:
        abort(404)
    if action == "hide":
        db.execute("UPDATE reviews SET hidden = 1 WHERE id = ?", (review_id,))
        flash("Fikr yaşirildi.")
    elif action == "show":
        db.execute("UPDATE reviews SET hidden = 0 WHERE id = ?", (review_id,))
        flash("Fikr qayta kōrsatildi.")
    elif action == "delete":
        db.execute("DELETE FROM reviews WHERE id = ?", (review_id,))
        flash("Fikr ōçirildi.")
    else:
        abort(404)
    db.commit()
    log_action(f"review_{action}", f"#{review_id} {row['name']}", row["text"][:120])
    return _back(url_for("admin.reviews"))


@bp.get("/messages")
def messages():
    rows, pager = _paged("SELECT * FROM messages ORDER BY id DESC", (), "SELECT COUNT(*) FROM messages")
    _mark_seen("messages")
    return render_template("admin/messages.html", rows=rows, pager=pager)


@bp.post("/messages/<int:message_id>/delete")
def message_delete(message_id):
    db = community.get_db()
    row = db.execute("SELECT id, name, text FROM messages WHERE id = ?", (message_id,)).fetchone()
    if row is None:
        abort(404)
    db.execute("DELETE FROM messages WHERE id = ?", (message_id,))
    db.commit()
    log_action("message_delete", f"#{message_id} {row['name']}", row["text"][:120])
    flash("Xabar ōçirildi.")
    return _back(url_for("admin.messages"))


# ---------------------------------------------------------------- imtihon va sertifikatlar
@bp.get("/certificates")
def certificates():
    q = request.args.get("q", "").strip()[:100]
    where, params = "1 = 1", []
    if q:
        where, params = "(LOWER(c.id) LIKE ? ESCAPE '\\' OR LOWER(c.name) LIKE ? ESCAPE '\\')", [_like(q), _like(q)]
    rows, pager = _paged(
        "SELECT c.*, u.full_name AS account, u.username FROM certificates c LEFT JOIN users u ON u.id = c.user_id "
        f"WHERE {where} ORDER BY c.issued_at DESC",
        params, f"SELECT COUNT(*) FROM certificates c WHERE {where}",
    )
    _mark_seen("certificates")
    return render_template("admin/certificates.html", rows=rows, pager=pager, q=q)


@bp.post("/certificates/<cert_id>/delete")
def certificate_delete(cert_id):
    db = community.get_db()
    row = db.execute("SELECT id, name, level, percent FROM certificates WHERE id = ?", (cert_id,)).fetchone()
    if row is None:
        abort(404)
    db.execute("DELETE FROM certificates WHERE id = ?", (cert_id,))
    db.commit()
    log_action("certificate_delete", row["id"], f"{row['name']}, {row['level']}, {row['percent']}%")
    flash(f"Sertifikat {row['id']} ōçirildi — tekşiriş sahifasi endi uni “topilmadi” deb kōrsatadi.")
    return _back(url_for("admin.certificates"))


@bp.get("/attempts")
def attempts():
    rows, pager = _paged(
        "SELECT a.id, a.level, a.lang, a.name, a.started_at, a.deadline, a.finished, a.ended_reason, "
        "u.full_name AS account, u.id AS uid, c.id AS cert_id FROM exam_attempts a "
        "LEFT JOIN users u ON u.id = a.user_id LEFT JOIN certificates c ON c.attempt_id = a.id "
        "ORDER BY a.started_at DESC",
        (), "SELECT COUNT(*) FROM exam_attempts",
    )
    return render_template("admin/attempts.html", rows=rows, pager=pager, now=time.time())


@bp.post("/attempts/<attempt_id>/delete")
def attempt_delete(attempt_id):
    db = community.get_db()
    row = db.execute("SELECT id, name, level FROM exam_attempts WHERE id = ?", (attempt_id,)).fetchone()
    if row is None:
        abort(404)
    db.execute("DELETE FROM exam_attempts WHERE id = ?", (attempt_id,))
    db.commit()
    log_action("attempt_delete", row["id"], f"{row['name']}, {row['level']}")
    flash("Imtihon urinişi ōçirildi (sertifikat bōlsa, u alohida qoladi).")
    return _back(url_for("admin.attempts"))


# ---------------------------------------------------------------- sinov rejimi: sōrovnoma va manbalar
SURVEY_LABELS = {
    "role": {"pupil": "Maktab ōquvçisi", "student": "Talaba", "teacher": "Ōqituvçi", "parent": "Ota-ona", "other": "Boşqa"},
    "favorite": {"lessons": "Darslar", "games": "Ōyinlar", "exam": "Imtihon va sertifikat",
                 "materials": "Qōşimça materiallar", "other": "Boşqa"},
    "recommend": {"yes": "👍 Ha", "maybe": "🤔 Balki", "no": "👎 Yōq"},
}


def _survey_summary(db):
    total = db.execute("SELECT COUNT(*) FROM survey_responses").fetchone()[0]
    average = db.execute("SELECT AVG(clarity) FROM survey_responses").fetchone()[0]
    summary = {"total": total, "average": round(float(average), 1) if average is not None else None}
    for column, labels in SURVEY_LABELS.items():
        counts = dict(db.execute(f"SELECT {column}, COUNT(*) FROM survey_responses GROUP BY {column}").fetchall())
        summary[column] = _bars(sorted(((labels.get(key, key), n) for key, n in counts.items()), key=lambda p: -p[1]), 10)
    clarity = dict(db.execute("SELECT clarity, COUNT(*) FROM survey_responses GROUP BY clarity").fetchall())
    summary["clarity"] = _bars([(f"{'★' * n}{'☆' * (5 - n)}  {n}", clarity.get(n, 0)) for n in (5, 4, 3, 2, 1)])
    yes = sum(n for key, n in db.execute("SELECT recommend, COUNT(*) FROM survey_responses GROUP BY recommend").fetchall()
              if key == "yes")
    summary["recommend_share"] = round(yes * 100 / total) if total else None
    return summary


@bp.get("/survey")
def survey():
    db = community.get_db()
    only_text = request.args.get("text") == "1"
    where = "s.missing <> ''" if only_text else "1 = 1"
    rows, pager = _paged(
        "SELECT s.*, u.full_name, u.username FROM survey_responses s LEFT JOIN users u ON u.id = s.user_id "
        f"WHERE {where} ORDER BY s.id DESC",
        (), f"SELECT COUNT(*) FROM survey_responses s WHERE {where}",
    )
    summary = _survey_summary(db)
    _mark_seen("survey")
    return render_template("admin/survey.html", rows=rows, pager=pager, summary=summary, labels=SURVEY_LABELS,
                           only_text=only_text)


@bp.get("/survey.csv")
def survey_csv():
    rows = community.get_db().execute(
        "SELECT s.id, s.created_at, u.full_name, u.username, s.role, s.clarity, s.favorite, s.recommend, s.missing, "
        "s.lang, s.source FROM survey_responses s LEFT JOIN users u ON u.id = s.user_id ORDER BY s.id"
    ).fetchall()
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["id", "vaqt", "ism", "username", "rol", "tuşunarlilik", "yoqqan", "tavsiya", "izoh", "til", "manba"])
    for row in rows:
        writer.writerow([_csv_cell(value) for value in row])
    log_action("survey_export", f"{len(rows)} ta javob")
    return Response("\ufeff" + out.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=sorovnoma.csv"})


@bp.post("/survey/<int:response_id>/delete")
def survey_delete(response_id):
    db = community.get_db()
    row = db.execute("SELECT id, missing FROM survey_responses WHERE id = ?", (response_id,)).fetchone()
    if row is None:
        abort(404)
    db.execute("DELETE FROM survey_responses WHERE id = ?", (response_id,))
    db.commit()
    log_action("survey_delete", f"#{response_id}", row["missing"][:120])
    flash("Sōrovnoma javobi ōçirildi.")
    return _back(url_for("admin.survey"))


def _source_stats(db):
    stats = {}

    def merge(sql, key, params=()):
        for source, count in db.execute(sql, params).fetchall():
            if source:
                stats.setdefault(source, {"source": source, "visits": 0, "week": 0, "users": 0, "surveys": 0})[key] = count

    week_ago = (datetime.now(timezone.utc) - timedelta(days=7)).strftime("%Y-%m-%d")
    merge("SELECT source, SUM(count) FROM source_visits GROUP BY source", "visits")
    merge("SELECT source, SUM(count) FROM source_visits WHERE day >= ? GROUP BY source", "week", (week_ago,))
    merge("SELECT source, COUNT(*) FROM users WHERE source <> '' GROUP BY source", "users")
    merge("SELECT source, COUNT(*) FROM survey_responses WHERE source <> '' GROUP BY source", "surveys")
    rows = sorted(stats.values(), key=lambda row: (-row["visits"], -row["users"], row["source"]))
    for row in rows:
        row["conversion"] = round(row["users"] * 100 / row["visits"]) if row["visits"] else None
    return rows


@bp.get("/sources")
def sources():
    import beta

    db = community.get_db()
    rows = _source_stats(db)
    site = (current_app.config.get("SITE_URL") or request.host_url).rstrip("/")
    name = beta.clean_source(request.args.get("name"))
    return render_template(
        "admin/sources.html", rows=rows, site=site, name=name, raw_name=request.args.get("name", "")[:60],
        bars=_bars([(row["source"], row["visits"]) for row in rows], 12),
        direct=db.execute("SELECT COUNT(*) FROM users WHERE source = ''").fetchone()[0],
    )


# ---------------------------------------------------------------- audit
@bp.get("/log")
def audit_log():
    rows, pager = _paged("SELECT * FROM admin_log ORDER BY id DESC", (), "SELECT COUNT(*) FROM admin_log")
    return render_template("admin/log.html", rows=rows, pager=pager)


def init_app(app):
    app.config.setdefault("ADMIN_USERNAME", config.ADMIN_USERNAME)
    app.config.setdefault("ADMIN_PASSWORD_HASH", config.ADMIN_PASSWORD_HASH)
    app.config.setdefault("ADMIN_IDLE_MINUTES", config.ADMIN_IDLE_MINUTES)
    app.config.setdefault("RATE_LIMIT_ADMIN", config.RATE_LIMIT_ADMIN)
    app.register_blueprint(bp)
