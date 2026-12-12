"""Foydalanuvçi ishlarini akkauntda saqlaş: istalgan qurilmadan kirganda kelgan joyidan davom etiş.

Saqlanadi (bitta JSON hujjat, user_progress jadvali):
    done      — tugatilgan darslar (dars kalitlari)
    stars     — ōyin yulduzlari: {ōyin: [daraja bōyiça 0–3]}
    settings  — mavzu (theme), şrift/rang (look), tanlangan kod tili (code_lang)
    last      — oxirgi oçilgan sahifa: {path, title, scroll (0–1), at}

    GET  /api/progress  → {"ok": true, "data": {...}, "updated_at": 1765...}
    POST /api/progress  {"data": {...}} — hujjat tōliq almaştiriladi (tekşirilib, tozalanib)

Brauzer yuborgan ma’lumotga işonilmaydi: faqat ma’lum kalitlar, mavjud darslar/ōyinlar va çeklangan
qiymatlar saqlanadi. Birlaştiriş (bir neça qurilma) brauzerda — static/js/sync.js.
"""

import json
import re
import time

from flask import Blueprint, current_app, jsonify

import auth
import community
import security
from games import GAMES_BY_SLUG

bp = Blueprint("progress", __name__)

MAX_BODY = 64 * 1024
HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
CODE_LANG_RE = re.compile(r"^[a-z0-9+#-]{1,20}$")
THEMES = ("light", "dark")


def _number(value, low, high):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if number != number or not low <= number <= high:  # NaN yoki çegaradan taşqari
        return None
    return number


def clean_progress(data):
    """Faqat ruxsat etilgan kalitlar va qiymatlar. Notōḡri qismlar jim taşlab yuboriladi."""
    data = data if isinstance(data, dict) else {}
    lessons = current_app.config["YD_LESSONS"]
    result = {"done": [], "stars": {}, "settings": {}, "last": None}

    done = data.get("done")
    if isinstance(done, list):
        seen = set()
        for key in done[: len(lessons) + 10]:
            if isinstance(key, str) and key in lessons and key not in seen:
                seen.add(key)
                result["done"].append(key)

    stars = data.get("stars")
    if isinstance(stars, dict):
        for slug, values in stars.items():
            game = GAMES_BY_SLUG.get(slug)
            if game is None or not isinstance(values, list):
                continue
            levels = []
            for value in values[: game["levels"]]:
                number = _number(value, 0, 3)
                levels.append(int(number) if number is not None else 0)
            if any(levels):
                result["stars"][slug] = levels

    settings = data.get("settings")
    if isinstance(settings, dict):
        if settings.get("theme") in THEMES:
            result["settings"]["theme"] = settings["theme"]
        code_lang = settings.get("code_lang")
        if isinstance(code_lang, str) and CODE_LANG_RE.match(code_lang):
            result["settings"]["code_lang"] = code_lang
        look = settings.get("look")
        if isinstance(look, dict):
            clean_look = {}
            zoom = _number(look.get("zoom"), 0.5, 2)
            if zoom is not None:
                clean_look["zoom"] = round(zoom, 2)
            for key in ("bg", "accent"):
                if isinstance(look.get(key), str) and HEX_RE.match(look[key]):
                    clean_look[key] = look[key]
            if clean_look:
                result["settings"]["look"] = clean_look

    last = data.get("last")
    if isinstance(last, dict):
        path = auth.safe_next(last.get("path"), default="")
        if path and not path.startswith(("/api/", "/auth/")):
            scroll = _number(last.get("scroll"), 0, 1)
            at = _number(last.get("at"), 0, time.time() + 86400)
            result["last"] = {
                "path": path,
                "title": security.clean_text(last.get("title"), 200, multiline=False),
                "scroll": round(scroll, 4) if scroll is not None else 0,
                "at": int(at) if at is not None else int(time.time()),
            }
    return result


def _user_or_401():
    user = auth.current_user()
    if user is None:
        return None, (jsonify({"ok": False, "error": "login_required"}), 401)
    return user, None


@bp.get("/api/progress")
def get_progress():
    user, failure = _user_or_401()
    if failure:
        return failure
    row = community.get_db().execute(
        "SELECT data, updated_at FROM user_progress WHERE user_id = ?", (user["id"],)
    ).fetchone()
    data = {"done": [], "stars": {}, "settings": {}, "last": None}
    updated_at = 0
    if row is not None:
        try:
            data = clean_progress(json.loads(row["data"]))
        except ValueError:
            pass
        updated_at = row["updated_at"]
    response = jsonify({"ok": True, "data": data, "updated_at": updated_at, "user": user["id"]})
    response.headers["Cache-Control"] = "no-store"
    return response


@bp.post("/api/progress")
def save_progress():
    user, failure = _user_or_401()
    if failure:
        return failure
    payload = community.payload()
    data = clean_progress(payload.get("data"))
    body = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    if len(body.encode("utf-8")) > MAX_BODY:
        return community.error("too_large", 413)
    moment = time.time()
    db = community.get_db()
    db.execute(
        "INSERT INTO user_progress (user_id, data, updated_at) VALUES (?, ?, ?) "
        "ON CONFLICT (user_id) DO UPDATE SET data = excluded.data, updated_at = excluded.updated_at",
        (user["id"], body, moment),
    )
    db.commit()
    return jsonify({"ok": True, "updated_at": moment})


def init_app(app):
    app.register_blueprint(bp)
