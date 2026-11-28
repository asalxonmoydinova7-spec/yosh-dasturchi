"""Jamiyat funksiyalari: kōrişlar, onlayn foydalanuvçilar, şarhlar, boḡlaniş va Telegram bot.

Barça ma’lumotlar SQLite bazasida saqlanadi (config.DATABASE).
API manzillari til prefiksisiz: /api/...
"""

import html
import json
import re
import sqlite3
import threading
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from flask import Blueprint, current_app, g, jsonify, request, url_for

import config
from i18n import DEFAULT_LANGUAGE, LANGUAGES, pick

bp = Blueprint("community", __name__)

KINDS = ("praise", "suggestion", "issue")
TOPICS = ("question", "cooperation", "school", "lesson_request", "other")
KIND_LABELS = {"praise": "👍 Maqtov", "suggestion": "💡 Taklif", "issue": "🐞 Kamçilik"}
TOPIC_LABELS = {
    "question": "Savol",
    "cooperation": "Hamkorlik",
    "school": "Maktab/sinf uçun ulaş",
    "lesson_request": "Yangi dars/mavzu sōrovi",
    "other": "Boşqa",
}
SID_RE = re.compile(r"^[A-Za-z0-9_-]{8,64}$")

# community.js işlatadigan interfeys matnlari (window.YD.t)
JS_KEYS = (
    "sending", "send", "review_thanks", "reviews_empty", "reviews_count", "about_site", "guest",
    "err_generic", "err_too_fast", "err_rating", "err_text", "err_fields", "contact_thanks",
    "kind_praise", "kind_suggestion", "kind_issue", "star_n",
    "my_messages_empty", "message_delivered",
    *(f"topic_{topic}" for topic in TOPICS),
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS views (
    lesson_key TEXT PRIMARY KEY,
    count INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS presence (
    sid TEXT PRIMARY KEY,
    last_seen REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    target TEXT NOT NULL,
    rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    kind TEXT NOT NULL,
    name TEXT NOT NULL DEFAULT '',
    text TEXT NOT NULL,
    lang TEXT NOT NULL,
    created_at TEXT NOT NULL,
    hidden INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS reviews_target ON reviews (target, id);
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    contact TEXT NOT NULL,
    topic TEXT NOT NULL,
    text TEXT NOT NULL,
    lang TEXT NOT NULL,
    created_at TEXT NOT NULL,
    sid TEXT NOT NULL DEFAULT ''
);
"""


def migrate(db):
    """Eski bazaga yangi ustunlarni qōşadi (ma’lumotlar ōçmaydi)."""
    columns = {row[1] for row in db.execute("PRAGMA table_info(messages)")}
    if "sid" not in columns:
        db.execute("ALTER TABLE messages ADD COLUMN sid TEXT NOT NULL DEFAULT ''")
    db.execute("CREATE INDEX IF NOT EXISTS messages_sid ON messages (sid, id)")
    db.commit()

_last_post = {}
_post_lock = threading.Lock()


# ---------------------------------------------------------------- baza
def get_db():
    if "db" not in g:
        path = Path(current_app.config["DATABASE"])
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path, timeout=10)
        db.row_factory = sqlite3.Row
        db.executescript(SCHEMA)
        migrate(db)
        g.db = db
    return g.db


@bp.teardown_app_request
def close_db(_error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def now_iso():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def online_count(db):
    cutoff = time.time() - current_app.config["ONLINE_WINDOW"]
    return db.execute("SELECT COUNT(*) FROM presence WHERE last_seen >= ?", (cutoff,)).fetchone()[0]


def total_views(db):
    return db.execute("SELECT COALESCE(SUM(count), 0) FROM views").fetchone()[0]


def lesson_views(db, key):
    row = db.execute("SELECT count FROM views WHERE lesson_key = ?", (key,)).fetchone()
    return row[0] if row else 0


# ---------------------------------------------------------------- yordamçilar
def lessons():
    return current_app.config["YD_LESSONS"]


def valid_target(target):
    return target == "site" or target in lessons()


def target_info(target, lang):
    if target == "site":
        return None, None
    lesson = lessons().get(target)
    if lesson is None:
        return None, None
    number = f"{lesson['number']}. " if lesson.get("number") else ""
    url = url_for("lesson_page", lang=lang, chapter_id=lesson["chapter_id"], slug=lesson["slug"])
    return number + pick(lesson["title"], lang), url


def payload():
    data = request.get_json(silent=True)
    if data is None:
        data = request.form.to_dict()
    return data if isinstance(data, dict) else {}


def clean(value, limit):
    text = str(value or "").replace("\r\n", "\n").strip()
    return text[:limit]


def client_ip():
    # X-Forwarded-For’ni bu yerda ōqimaymiz: uni istalgan mijoz soxtalaştira oladi.
    # Tunnel (cloudflared/ngrok) orqali kelgan sōrovlarda haqiqiy IP’ni app.py’dagi
    # TrustedProxyFix remote_addr’ga yozib qōyadi — faqat şu kompyuterdagi tunnelga işoniladi.
    return request.remote_addr or "?"


@bp.before_app_request
def reject_foreign_posts():
    """Boşqa saytlardan (boşqa Origin) /api/ ga yuborilgan POST sōrovlarini rad etiş."""
    if request.method != "POST" or not request.path.startswith("/api/"):
        return None
    origin = request.headers.get("Origin")
    if not origin or origin == "null":
        return None  # eski brauzerlar va sendBeacon Origin yubormasligi mumkin
    if urllib.parse.urlsplit(origin).netloc.lower() != request.host.lower():
        return error("bad_origin", 403)
    return None


def throttled(kind):
    """True — şu IP yaqinda yuborgan, kutiş kerak."""
    interval = current_app.config["POST_INTERVAL"]
    if interval <= 0:
        return False
    key = (kind, client_ip())
    moment = time.time()
    with _post_lock:
        if moment - _last_post.get(key, 0) < interval:
            return True
        _last_post[key] = moment
        if len(_last_post) > 5000:
            for old_key, stamp in list(_last_post.items()):
                if moment - stamp > interval:
                    del _last_post[old_key]
    return False


def error(code, status=400):
    return jsonify({"ok": False, "error": code}), status


def review_dict(row, lang):
    title, url = target_info(row["target"], lang)
    return {
        "id": row["id"],
        "target": row["target"],
        "target_title": title,
        "target_url": url,
        "rating": row["rating"],
        "kind": row["kind"],
        "name": row["name"],
        "text": row["text"],
        "created_at": row["created_at"],
    }


# ---------------------------------------------------------------- Telegram
def send_telegram(text):
    """Adminga xabar yuboradi. Token yoki chat ID bōlmasa — jim ōtkazib yuboriladi."""
    token = current_app.config.get("BOT_TOKEN")
    chat_id = current_app.config.get("ADMIN_CHAT_ID")
    if not token or not chat_id:
        return False
    logger = current_app.logger

    def worker():
        body = json.dumps(
            {"chat_id": chat_id, "text": text[:4000], "parse_mode": "HTML", "disable_web_page_preview": True}
        ).encode("utf-8")
        req = urllib.request.Request(
            f"https://api.telegram.org/bot{token}/sendMessage",
            data=body,
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=config.TELEGRAM_TIMEOUT) as response:
                response.read()
        except Exception as exc:  # internet uzilişi yoki Telegram xatosi saytni tōxtatmasin
            logger.warning("Telegram xabari yuborilmadi: %s", exc)

    # Alohida oqimda: foydalanuvçi javobni Telegram’ni kutmasdan darhol oladi
    try:
        threading.Thread(target=worker, daemon=True).start()
    except Exception as exc:
        logger.warning("Telegram oqimi işga tuşmadi: %s", exc)
        return False
    return True


def esc(value):
    return html.escape(str(value or ""), quote=False)


# ---------------------------------------------------------------- API
@bp.post("/api/presence")
def presence():
    sid = str(payload().get("sid", ""))
    if not SID_RE.match(sid):
        return error("bad_sid")
    db = get_db()
    moment = time.time()
    db.execute(
        "INSERT INTO presence (sid, last_seen) VALUES (?, ?) ON CONFLICT(sid) DO UPDATE SET last_seen = excluded.last_seen",
        (sid, moment),
    )
    db.execute("DELETE FROM presence WHERE last_seen < ?", (moment - 86400,))
    db.commit()
    return jsonify({"ok": True, "online": online_count(db), "total_views": total_views(db)})


@bp.post("/api/views")
def add_view():
    key = str(payload().get("key", ""))
    if key not in lessons():
        return error("bad_lesson", 404)
    db = get_db()
    db.execute(
        "INSERT INTO views (lesson_key, count) VALUES (?, 1) ON CONFLICT(lesson_key) DO UPDATE SET count = count + 1",
        (key,),
    )
    db.commit()
    return jsonify({"ok": True, "views": lesson_views(db, key), "total_views": total_views(db)})


@bp.get("/api/stats")
def stats():
    db = get_db()
    result = {"ok": True, "online": online_count(db), "total_views": total_views(db)}
    key = request.args.get("lesson")
    if key:
        if key not in lessons():
            return error("bad_lesson", 404)
        result["views"] = lesson_views(db, key)
    return jsonify(result)


@bp.get("/api/reviews")
def list_reviews():
    target = request.args.get("target", "all")
    lang = request.args.get("lang", DEFAULT_LANGUAGE)
    lang = lang if lang in LANGUAGES else DEFAULT_LANGUAGE
    try:
        limit = max(1, min(int(request.args.get("limit", 50)), 200))
        offset = max(0, int(request.args.get("offset", 0)))
    except ValueError:
        return error("bad_paging")
    if target != "all" and not valid_target(target):
        return error("bad_target", 404)

    where, params = "hidden = 0", []
    if target != "all":
        where += " AND target = ?"
        params.append(target)
    db = get_db()
    summary = db.execute(f"SELECT COUNT(*), AVG(rating) FROM reviews WHERE {where}", params).fetchone()
    distribution = {str(n): 0 for n in range(1, 6)}
    for row in db.execute(f"SELECT rating, COUNT(*) FROM reviews WHERE {where} GROUP BY rating", params):
        distribution[str(row[0])] = row[1]
    rows = db.execute(
        f"SELECT * FROM reviews WHERE {where} ORDER BY id DESC LIMIT ? OFFSET ?", [*params, limit, offset]
    ).fetchall()
    return jsonify(
        {
            "ok": True,
            "count": summary[0],
            "average": round(summary[1], 2) if summary[1] is not None else None,
            "distribution": distribution,
            "reviews": [review_dict(row, lang) for row in rows],
        }
    )


@bp.post("/api/reviews")
def add_review():
    data = payload()
    if data.get("website"):  # bot tōldiradigan yaşirin maydon
        return jsonify({"ok": True})
    target = str(data.get("target", "site"))
    kind = str(data.get("kind", "praise"))
    lang = str(data.get("lang", DEFAULT_LANGUAGE))
    try:
        rating = int(data.get("rating", 0))
    except (TypeError, ValueError):
        rating = 0
    name = clean(data.get("name"), 60)
    text = clean(data.get("text"), 2000)

    if not valid_target(target):
        return error("bad_target")
    if not 1 <= rating <= 5:
        return error("bad_rating")
    if kind not in KINDS:
        return error("bad_kind")
    if len(text) < 3:
        return error("short_text")
    if lang not in LANGUAGES:
        lang = DEFAULT_LANGUAGE
    if throttled("review"):
        return error("too_fast", 429)

    db = get_db()
    cursor = db.execute(
        "INSERT INTO reviews (target, rating, kind, name, text, lang, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (target, rating, kind, name, text, lang, now_iso()),
    )
    db.commit()
    row = db.execute("SELECT * FROM reviews WHERE id = ?", (cursor.lastrowid,)).fetchone()
    review = review_dict(row, lang)

    where = f"📖 {esc(review['target_title'])}" if review["target_title"] else "🌐 Sayt haqida"
    send_telegram(
        "⭐ <b>Yangi şarh</b>\n"
        f"{where}\n"
        f"Baho: {'★' * rating}{'☆' * (5 - rating)} ({rating}/5)\n"
        f"Turi: {KIND_LABELS[kind]}\n"
        f"Ism: {esc(name) or '—'} · Til: {lang}\n\n"
        f"{esc(text)}"
    )
    return jsonify({"ok": True, "review": review}), 201


@bp.post("/api/contact")
def contact():
    data = payload()
    if data.get("website"):
        return jsonify({"ok": True})
    name = clean(data.get("name"), 80)
    contact_info = clean(data.get("contact"), 120)
    topic = str(data.get("topic", "question"))
    text = clean(data.get("text"), 3000)
    lang = str(data.get("lang", DEFAULT_LANGUAGE))
    sid = str(data.get("sid", ""))
    sid = sid if SID_RE.match(sid) else ""

    if len(name) < 2:
        return error("bad_name")
    if len(contact_info) < 3:
        return error("bad_contact")
    if topic not in TOPICS:
        return error("bad_topic")
    if len(text) < 5:
        return error("short_text")
    if lang not in LANGUAGES:
        lang = DEFAULT_LANGUAGE
    if throttled("contact"):
        return error("too_fast", 429)

    db = get_db()
    cursor = db.execute(
        "INSERT INTO messages (name, contact, topic, text, lang, created_at, sid) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (name, contact_info, topic, text, lang, now_iso(), sid),
    )
    db.commit()
    row = db.execute("SELECT * FROM messages WHERE id = ?", (cursor.lastrowid,)).fetchone()
    send_telegram(
        "✉️ <b>Yangi xabar (Boḡlaniş)</b>\n"
        f"Mavzu: {esc(TOPIC_LABELS[topic])}\n"
        f"Ism: {esc(name)}\n"
        f"Aloqa: {esc(contact_info)}\n"
        f"Til: {lang}\n\n"
        f"{esc(text)}"
    )
    return jsonify({"ok": True, "message": message_dict(row)}), 201


def message_dict(row):
    return {
        "id": row["id"],
        "name": row["name"],
        "contact": row["contact"],
        "topic": row["topic"],
        "text": row["text"],
        "created_at": row["created_at"],
    }


@bp.get("/api/contact/mine")
def my_messages():
    """Şu brauzerdan (sid) yuborilgan xabarlar — faqat egasiga kōrinadi."""
    sid = request.args.get("sid", "")
    if not SID_RE.match(sid):
        return error("bad_sid")
    rows = get_db().execute(
        "SELECT * FROM messages WHERE sid = ? ORDER BY id DESC LIMIT 50", (sid,)
    ).fetchall()
    return jsonify({"ok": True, "messages": [message_dict(row) for row in rows]})


def init_app(app, lessons_by_key):
    app.config.setdefault("DATABASE", config.DATABASE)
    app.config.setdefault("BOT_TOKEN", config.BOT_TOKEN)
    app.config.setdefault("ADMIN_CHAT_ID", config.ADMIN_CHAT_ID)
    app.config.setdefault("ONLINE_WINDOW", config.ONLINE_WINDOW)
    app.config.setdefault("POST_INTERVAL", config.POST_INTERVAL)
    app.config["YD_LESSONS"] = lessons_by_key
    app.register_blueprint(bp)
