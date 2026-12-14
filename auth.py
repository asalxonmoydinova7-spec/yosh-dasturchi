"""Kiriş: Telegram (Login Widget yoki WebApp initData) va Google (OAuth 2.0).

Standart: saytni faqat kirgan foydalanuvçi kōradi (LOGIN_REQUIRED). Kirmaganlarga faqat ikki usulli
kiriş sahifasi (templates/login.html) kōrsatiladi. Kirgan foydalanuvçi bitta “users” jadvalida
saqlanadi (auth_provider + provider_id), sessiya esa imzolangan HttpOnly, SameSite=Lax cookie’da.

Manzillar:
    GET  /auth/me                 — joriy foydalanuvçi va yoqilgan kiriş usullari
    POST /auth/telegram           — {"telegram": {...widget maydonlari...}} yoki {"init_data": "..."}
    GET  /auth/google?next=/uz/   — Google’ga yōnaltiradi (state + nonce + PKCE)
    GET  /auth/google/callback    — Google qaytaradigan manzil
    POST /auth/logout             — çiqiş

Telegram imzosi (soxta sōrovlarni bloklaş):
    Login Widget:  secret = SHA256(bot_token),                      hash = HMAC_SHA256(secret, data_check_string)
    WebApp:        secret = HMAC_SHA256("WebAppData", bot_token),   hash = HMAC_SHA256(secret, data_check_string)
    data_check_string — “hash”dan boşqa barça maydonlar, kalit bōyiça saralangan “kalit=qiymat”, “\\n” bilan.
"""

import base64
import hashlib
import hmac
import json
import re
import secrets
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

from flask import Blueprint, current_app, g, jsonify, redirect, request, session, url_for

import beta
import community
import config
import security

bp = Blueprint("auth", __name__, url_prefix="/auth")

PROVIDERS = ("telegram", "google")
GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_ISSUERS = ("https://accounts.google.com", "accounts.google.com")
OAUTH_STATE_TTL = 600  # Google oynasida neça soniya kutiş mumkin
INIT_DATA_MAX = 4096
AVATAR_HOSTS = ("t.me", "telegram.org", "telesco.pe", "googleusercontent.com")


# ---------------------------------------------------------------- yordamçilar
def now_iso():
    return community.now_iso()


def safe_next(value, default="/"):
    """Faqat şu saytdagi nisbiy manzil (“//evil.com” va “https://…” kabi oçiq yōnaltirişlarga qarşi)."""
    value = str(value or "")
    if (
        not value.startswith("/")
        or value.startswith("//")
        or "\\" in value
        or any(ord(ch) < 32 or ord(ch) == 127 for ch in value)
        or len(value) > 512
    ):
        return default
    return value


def safe_avatar(url):
    """Faqat https va ma’lum xostlar (Telegram, Google) — boşqa manzillar saqlanmaydi."""
    url = str(url or "").strip()
    if len(url) > 500:
        return ""
    parts = urllib.parse.urlsplit(url)
    host = (parts.hostname or "").lower()
    if parts.scheme != "https" or not any(host == item or host.endswith("." + item) for item in AVATAR_HOSTS):
        return ""
    return url


def clean_name(value):
    return security.clean_text(value, 100, multiline=False)


def error(code, status=400):
    return jsonify({"ok": False, "error": code}), status


# ---------------------------------------------------------------- foydalanuvçi va sessiya
def _session_alive():
    """Kiriş faqat şu taşrif uçun: brauzer yopilsa yoki LOGIN_IDLE_MINUTES davomida sahifa oçilmasa,
    sayt qayta oçilganda yana Telegram / Google tanlaş oynasi çiqadi.
    Natija: (sessiya tirikmi, “seen” hozir yangilandimi — oxirgi faollikni bazaga yoziş uçun)."""
    idle = current_app.config.get("LOGIN_IDLE_MINUTES", config.LOGIN_IDLE_MINUTES)
    now = time.time()
    seen = session.get("seen")
    if idle and (not isinstance(seen, (int, float)) or now - seen > idle * 60):
        return False, False
    if not isinstance(seen, (int, float)) or now - seen > 60:  # cookie har sōrovda emas, daqiqada bir yangilanadi
        session["seen"] = int(now)
        return True, True
    return True, False


def record_event(user_id, event, provider=""):
    """Kiriş-çiqiş jurnali (admin paneli): login, logout, expired, blocked. Xato kirişni tōxtatmaydi."""
    try:
        db = community.get_db()
        db.execute(
            "INSERT INTO login_events (user_id, event, provider, created_at) VALUES (?, ?, ?, ?)",
            (int(user_id), event, provider, now_iso()),
        )
        db.commit()
    except Exception as exc:  # noqa: BLE001
        current_app.logger.warning("Kiriş jurnaliga yozilmadi: %s", exc)


def current_user():
    """Joriy foydalanuvçi (users qatori) yoki None — sōrov davomida bir marta ōqiladi."""
    if "yd_user" in g:
        return g.yd_user
    user = None
    uid = session.get("uid")
    refreshed = False
    if isinstance(uid, int):
        alive, refreshed = _session_alive()
        if not alive:
            # Yangi taşrif: uzoq vaqt faollik bōlmadi — qayta kiriş sōraladi (natijalar akkauntda saqlanadi)
            record_event(uid, "expired")
            session.pop("uid", None)
            session.pop("seen", None)
            uid = None
    if isinstance(uid, int):
        db = community.get_db()
        user = db.execute(
            "SELECT id, auth_provider, provider_id, full_name, avatar_url, username, blocked FROM users WHERE id = ?",
            (uid,),
        ).fetchone()
        if user is not None and user["blocked"]:  # admin bloklagan — darhol çiqarib yuboriladi
            record_event(uid, "blocked", user["auth_provider"])
            user = None
            session.pop("uid", None)
            session.pop("seen", None)
        elif user is None:  # foydalanuvçi bazadan ōçirilgan — sessiya ham tozalanadi
            session.pop("uid", None)
        elif refreshed:
            db.execute("UPDATE users SET last_seen_at = ? WHERE id = ?", (now_iso(), uid))
            db.commit()
    g.yd_user = user
    return user


def current_user_id():
    user = current_user()
    return user["id"] if user is not None else None


def public_user(user):
    if user is None:
        return None
    return {
        "id": user["id"],
        "provider": user["auth_provider"],
        "name": user["full_name"],
        "avatar": user["avatar_url"],
    }


def upsert_user(provider, provider_id, full_name, avatar_url, username="", source=None):
    if provider not in PROVIDERS or not str(provider_id) or len(str(provider_id)) > 128:
        raise ValueError(provider)
    db = community.get_db()
    moment = now_iso()
    db.execute(
        "INSERT INTO users (auth_provider, provider_id, full_name, avatar_url, username, created_at, last_login_at, "
        "last_seen_at, source) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) "
        "ON CONFLICT (auth_provider, provider_id) DO UPDATE SET "
        "full_name = excluded.full_name, username = excluded.username, "
        # Bot orqali kirişda rasm kelmaydi — bōş bōlsa, avvalgi rasm saqlanib qoladi
        "avatar_url = CASE WHEN excluded.avatar_url <> '' THEN excluded.avatar_url ELSE users.avatar_url END, "
        "last_login_at = excluded.last_login_at, last_seen_at = excluded.last_seen_at",
        # source — faqat yangi akkauntga yoziladi (ON CONFLICT’da ōzgarmaydi): qayerdan kelgani
        (provider, str(provider_id), full_name, avatar_url, username, moment, moment, moment,
         beta.session_source() if source is None else source),
    )
    db.commit()
    return db.execute(
        "SELECT id, auth_provider, provider_id, full_name, avatar_url, username, blocked FROM users "
        "WHERE auth_provider = ? AND provider_id = ?",
        (provider, str(provider_id)),
    ).fetchone()


def login(user):
    """Sessiya fiksatsiyasiga qarşi: eski sessiya tōliq tozalanadi, yangi CSRF token beriladi."""
    admin_session = session.get("admin")  # admin paneliga kirgan bōlsa — u saqlanib qoladi
    kept = {key: session[key] for key in ("src", "src_seen") if key in session}  # qayerdan kelgani (beta.py)
    session.clear()
    session.update(kept)
    if admin_session:
        session["admin"] = admin_session
        import admin  # aylanma importdan qoçiş

        if admin.current_admin():
            admin.remember_owner(int(user["id"]))  # admin ōz akkauntida — boşqa qurilmalarda ham tugma kōrinsin
    session.permanent = False  # brauzer yopilganda kiriş ham tugaydi — keyingi safar yana kiriş oynasi
    session["uid"] = int(user["id"])
    session["seen"] = int(time.time())
    security.rotate_csrf()
    g.yd_user = user
    record_event(user["id"], "login", user["auth_provider"])


# ---------------------------------------------------------------- Telegram
_bot_lock = threading.Lock()
_bot_cache = {"username": None, "checked": 0.0}


def bot_token():
    return current_app.config.get("BOT_TOKEN") or ""


def bot_username():
    """@BotFather’dagi bot nomi: TELEGRAM_BOT_USERNAME yoki getMe (10 daqiqada bir martadan kōp emas)."""
    configured = current_app.config.get("TELEGRAM_BOT_USERNAME")
    if configured:
        return configured
    token = bot_token()
    if not token:
        return ""
    with _bot_lock:
        if _bot_cache["username"] is not None or time.time() - _bot_cache["checked"] < 600:
            return _bot_cache["username"] or ""
        _bot_cache["checked"] = time.time()
    try:
        with urllib.request.urlopen(f"https://api.telegram.org/bot{token}/getMe", timeout=config.TELEGRAM_TIMEOUT) as reply:
            username = json.loads(reply.read().decode("utf-8")).get("result", {}).get("username") or ""
    except (OSError, ValueError) as exc:
        current_app.logger.warning("Telegram getMe işlamadi: %s", exc)
        return ""
    with _bot_lock:
        _bot_cache["username"] = username
    return username


def bot_id():
    """Bot ID — tokenning “:” dan oldingi qismi (ommaviy ma’lumot, Telegram.Login.auth uçun kerak)."""
    head = bot_token().split(":", 1)[0]
    return int(head) if head.isdigit() else None


def _check_hash(data_check_string, secret_key, received):
    expected = hmac.new(secret_key, data_check_string.encode("utf-8"), hashlib.sha256).hexdigest()
    return isinstance(received, str) and hmac.compare_digest(expected, received.lower())


def _fresh(auth_date):
    try:
        stamp = int(auth_date)
    except (TypeError, ValueError):
        return False
    age = time.time() - stamp
    return -60 <= age <= current_app.config.get("TELEGRAM_AUTH_MAX_AGE", 86400)


def verify_widget(fields, token):
    """Telegram Login Widget ma’lumotlari. Tōḡri bōlsa — maydonlar lug‘ati, aks holda None."""
    if not token or not isinstance(fields, dict) or len(fields) > 20:
        return None
    if not all(isinstance(key, str) and isinstance(value, (str, int)) for key, value in fields.items()):
        return None
    values = {key: str(value) for key, value in fields.items()}
    received = values.pop("hash", "")
    check_string = "\n".join(f"{key}={values[key]}" for key in sorted(values))
    secret_key = hashlib.sha256(token.encode("utf-8")).digest()
    if not _check_hash(check_string, secret_key, received) or not _fresh(values.get("auth_date")):
        return None
    if not values.get("id", "").isdigit():
        return None
    return values


def verify_webapp(init_data, token):
    """Telegram WebApp (Mini App) initData qatori. Tōḡri bōlsa — foydalanuvçi lug‘ati, aks holda None."""
    if not token or not isinstance(init_data, str) or not init_data or len(init_data) > INIT_DATA_MAX:
        return None
    try:
        pairs = urllib.parse.parse_qsl(init_data, keep_blank_values=True, strict_parsing=True)
    except ValueError:
        return None
    values = dict(pairs)
    if len(values) != len(pairs):  # bir xil kalit ikki marta — soxta
        return None
    received = values.pop("hash", "")
    check_string = "\n".join(f"{key}={values[key]}" for key in sorted(values))
    secret_key = hmac.new(b"WebAppData", token.encode("utf-8"), hashlib.sha256).digest()
    if not _check_hash(check_string, secret_key, received) or not _fresh(values.get("auth_date")):
        return None
    try:
        user = json.loads(values.get("user", ""))
    except ValueError:
        return None
    if not isinstance(user, dict) or not str(user.get("id", "")).isdigit():
        return None
    return user


def _telegram_username(user):
    """Telegram @username (bōlsa): faqat harf, raqam va “_”, 5–32 belgi."""
    value = str(user.get("username") or "").strip().lstrip("@")
    return "@" + value if re.fullmatch(r"[A-Za-z0-9_]{5,32}", value) else ""


def _telegram_name(user):
    full = " ".join(part for part in (str(user.get("first_name") or ""), str(user.get("last_name") or "")) if part)
    return clean_name(full) or clean_name(user.get("username")) or "Telegram"


@bp.post("/telegram")
def telegram_login():
    token = bot_token()
    if not token:
        return error("telegram_disabled", 404)
    data = community.payload()
    if "init_data" in data:
        user = verify_webapp(data.get("init_data"), token)
    else:
        user = verify_widget(data.get("telegram"), token)
    if user is None:
        return error("bad_signature", 403)
    row = upsert_user(
        "telegram", str(user["id"]), _telegram_name(user), safe_avatar(user.get("photo_url")), _telegram_username(user)
    )
    if row["blocked"]:
        record_event(row["id"], "blocked", "telegram")
        return error("blocked", 403)
    login(row)
    return jsonify({"ok": True, "user": public_user(row)})


# ---------------------------------------------------------------- Telegram bot orqali kiriş (telefon raqamsiz)
# 1) Sayt: POST /auth/telegram/link → bir martalik token (sessiyada) va t.me/<bot>?start=login_<token> havolasi.
# 2) Foydalanuvçi Telegram’da “Start” bosadi → bot (webhook) saytdagi 4 xonali kodni kōrsatib, “✅ Ha, kiraman”
#    tugmasi bilan tasdiq sōraydi (begona havola bilan akkauntni boşqa brauzerga “berib yuboriş”dan himoya).
# 3) Sayt POST /auth/telegram/check bilan kutadi; tasdiqlangaç şu brauzerda kiriş amalga oşadi.
# Bazada token emas, faqat uning SHA-256 xeşi; havola 10 daqiqa amal qiladi va bir marta işlatiladi.
TG_LINK_TTL = 10 * 60
_webhook_lock = threading.Lock()
_webhook_state = {"url": None, "checked": 0.0}


def _token_hash(raw):
    return hashlib.sha256(str(raw).encode("utf-8")).hexdigest()


def webhook_secret():
    """Telegram har bir webhook sōroviga qōşadigan maxfiy sarlavha (tokendan hosil qilinadi)."""
    return hmac.new(bot_token().encode("utf-8"), b"yd-telegram-webhook", hashlib.sha256).hexdigest()[:48]


def public_base():
    return (current_app.config.get("SITE_URL") or request.url_root).rstrip("/")


def bot_login_enabled():
    if not (bot_token() and bot_username()) or not current_app.config.get("TELEGRAM_BOT_LOGIN", True):
        return False
    # Webhook faqat HTTPS manzilga ulanadi (lokal http’da — eski usul: Telegram oynasi)
    return bool(current_app.config.get("TESTING")) or public_base().startswith("https://")


def bot_api(method, payload):
    token = bot_token()
    if not token or current_app.config.get("TESTING"):
        return None
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/{method}",
        data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=config.TELEGRAM_TIMEOUT) as reply:
            return json.loads(reply.read().decode("utf-8"))
    except (OSError, ValueError) as exc:
        current_app.logger.warning("Telegram %s işlamadi: %s", method, exc)
        return None


def ensure_webhook():
    """Bot yangiliklari şu saytga kelsin (setWebhook) — har jarayonda bir marta, faqat HTTPS manzilga."""
    url = public_base() + url_for("auth.telegram_webhook")
    if not url.startswith("https://") or current_app.config.get("TESTING"):
        return False
    with _webhook_lock:
        if _webhook_state["url"] == url:
            return True
        if time.time() - _webhook_state["checked"] < 60:
            return False
        _webhook_state["checked"] = time.time()
    result = bot_api("setWebhook", {
        "url": url, "secret_token": webhook_secret(), "allowed_updates": ["message", "callback_query"],
    })
    if result and result.get("ok"):
        with _webhook_lock:
            _webhook_state["url"] = url
        return True
    return False


@bp.post("/telegram/link")
def telegram_link():
    if not bot_login_enabled():
        return error("telegram_disabled", 404)
    ensure_webhook()
    raw = secrets.token_urlsafe(24)  # 32 belgi: A-Z a-z 0-9 _ -
    code = str(1000 + secrets.randbelow(9000))
    now = time.time()
    db = community.get_db()
    db.execute("DELETE FROM tg_logins WHERE created_at < ?", (now - 86400,))
    db.execute(
        "INSERT INTO tg_logins (token_hash, code, created_at, status, source) VALUES (?, ?, ?, 'pending', ?)",
        (_token_hash(raw), code, now, beta.session_source()),
    )
    db.commit()
    session["tg_link"] = raw
    username = bot_username()
    return jsonify({
        "ok": True, "code": code, "ttl": TG_LINK_TTL,
        "url": f"https://t.me/{username}?start=login_{raw}",
        "app_url": f"tg://resolve?domain={username}&start=login_{raw}",
    })


@bp.post("/telegram/check")
def telegram_check():
    raw = session.get("tg_link")
    if not raw:
        return jsonify({"ok": True, "status": "none"})
    db = community.get_db()
    row = db.execute("SELECT * FROM tg_logins WHERE token_hash = ?", (_token_hash(raw),)).fetchone()
    if row is None or time.time() - float(row["created_at"]) > TG_LINK_TTL:
        session.pop("tg_link", None)
        return jsonify({"ok": True, "status": "expired"})
    if row["status"] in ("pending", "started"):
        return jsonify({"ok": True, "status": row["status"]})
    db.execute("DELETE FROM tg_logins WHERE id = ?", (row["id"],))
    db.commit()
    session.pop("tg_link", None)
    if row["status"] != "ok":
        return jsonify({"ok": True, "status": row["status"]})  # denied / blocked
    user = db.execute(
        "SELECT id, auth_provider, provider_id, full_name, avatar_url, username, blocked FROM users WHERE id = ?",
        (row["user_id"],),
    ).fetchone()
    if user is None:
        return jsonify({"ok": True, "status": "expired"})
    if user["blocked"]:
        record_event(user["id"], "blocked", "telegram")
        return jsonify({"ok": True, "status": "blocked"})
    login(user)
    return jsonify({"ok": True, "status": "ok", "user": public_user(user)})


BOT_TEXTS = {
    "confirm": "🔐 <b>Yoş dasturçi</b> saytiga kiriş sōrovi\n\nSaytdagi kod: <b>{code}</b>\n\n"
               "Bu sizmisiz? Agar havolani ōzingiz bosmagan bōlsangiz, «Yōq»ni bosing.",
    "yes": "✅ Ha, kiraman",
    "no": "❌ Yōq",
    "done": "✅ <b>Tayyor!</b> Brauzerga qayting — sayt ōzi oçiladi. Yoki pastdagi «🌐 Saytni oçiş»ni bosing — "
            "u ham sizni avtomatik kiritadi.\n\n🕒 {time} (Toşkent vaqti)\n"
            "Agar bu siz bōlmasangiz, saytdagi «Boḡlaniş» orqali bizga xabar bering.",
    "denied": "❌ Kiriş rad etildi. Akkauntingiz xavfsiz.",
    "blocked": "🚫 Akkauntingiz bloklangan. Savollar bōlsa, sayt administratoriga yozing.",
    "expired": "⌛ Bu havola eskirgan yoki allaqaçon işlatilgan. Saytda «Telegram orqali kiriş»ni qayta bosing.",
    "welcome": "👋 Salom! Bu — <b>Yoş dasturçi</b> saytining boti.\n\n"
               "Pastdagi «🌐 Saytni oçiş» tugmasini bosing — sayt oçiladi va siz avtomatik kirasiz.\n"
               "⏳ Tugma 10 daqiqa va bir marta amal qiladi; keyin /start ni qayta yuboring.",
    "open_site": "🌐 Saytni oçiş",
    "open_in_tg": "📱 Telegram ičida oçiş",
}


def _lang_path(sender):
    code = str((sender or {}).get("language_code") or "")[:2]
    return f"/{code}/" if code in ("ru", "en") else "/uz/"


def magic_link(user_id, path="/uz/"):
    """Bir martalik shaxsiy kiriş havolasi: qaysi brauzerda oçilsa ham, şu foydalanuvçi bilan kiradi.
    Faqat botning şu foydalanuvçiga yozgan xabarida beriladi; 10 daqiqa, bir marta."""
    raw = secrets.token_urlsafe(24)
    db = community.get_db()
    db.execute("DELETE FROM tg_logins WHERE created_at < ?", (time.time() - 86400,))
    db.execute(
        "INSERT INTO tg_logins (token_hash, code, created_at, status, user_id) VALUES (?, '', ?, 'magic', ?)",
        (_token_hash(raw), time.time(), int(user_id)),
    )
    db.commit()
    return public_base() + url_for("auth.telegram_open", t=raw, next=path)


def _site_buttons(user_id=None, sender=None):
    path = _lang_path(sender)
    site = public_base() + path
    open_url = magic_link(user_id, path) if user_id else site
    rows = [[{"text": BOT_TEXTS["open_site"], "url": open_url}]]
    if site.startswith("https://"):
        rows.append([{"text": BOT_TEXTS["open_in_tg"], "web_app": {"url": site}}])  # Mini App — initData bilan kiradi
    return {"inline_keyboard": rows}


@bp.get("/telegram/open")
def telegram_open():
    """Botdagi “🌐 Saytni oçiş” tugmasi: bir martalik havola bilan şu brauzerda kiriş va kerakli sahifaga ōtiş."""
    target = safe_next(request.args.get("next"), "/uz/")
    raw = str(request.args.get("t") or "")[:100]
    db = community.get_db()
    row = db.execute(
        "SELECT * FROM tg_logins WHERE token_hash = ? AND status = 'magic'", (_token_hash(raw),)
    ).fetchone() if raw else None
    if row is not None:
        db.execute("DELETE FROM tg_logins WHERE id = ?", (row["id"],))  # bir marta işlatiladi
        db.commit()
    if row is None or time.time() - float(row["created_at"]) > TG_LINK_TTL:
        return redirect(target + "#login-expired")
    user = db.execute(
        "SELECT id, auth_provider, provider_id, full_name, avatar_url, username, blocked FROM users WHERE id = ?",
        (row["user_id"],),
    ).fetchone()
    if user is None:
        return redirect(target)
    if user["blocked"]:
        record_event(user["id"], "blocked", "telegram")
        return redirect(target)
    login(user)
    response = redirect(target)
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    return response


def _bot_message(message):
    chat, sender = message.get("chat") or {}, message.get("from") or {}
    if chat.get("type") != "private" or sender.get("is_bot") or not str(sender.get("id", "")).isdigit():
        return
    match = re.fullmatch(r"/start login_([A-Za-z0-9_-]{20,64})", str(message.get("text") or "").strip())
    if not match:
        # Oddiy /start (yoki istalgan xabar): akkaunt tayyorlanadi va “Saytni oçiş” bir bosişda kiritadi
        user = upsert_user("telegram", str(sender["id"]), _telegram_name(sender), "", _telegram_username(sender),
                           source="telegram_bot")
        if user["blocked"]:
            bot_api("sendMessage", {"chat_id": chat["id"], "text": BOT_TEXTS["blocked"]})
            return
        bot_api("sendMessage", {"chat_id": chat["id"], "text": BOT_TEXTS["welcome"], "parse_mode": "HTML",
                                "reply_markup": _site_buttons(user["id"], sender)})
        return
    db = community.get_db()
    row = db.execute("SELECT * FROM tg_logins WHERE token_hash = ?", (_token_hash(match.group(1)),)).fetchone()
    if row is None or row["status"] not in ("pending", "started") or time.time() - float(row["created_at"]) > TG_LINK_TTL:
        bot_api("sendMessage", {"chat_id": chat["id"], "text": BOT_TEXTS["expired"]})
        return
    db.execute("UPDATE tg_logins SET status = 'started', tg_id = ? WHERE id = ?", (str(sender["id"]), row["id"]))
    db.commit()
    bot_api("sendMessage", {
        "chat_id": chat["id"], "parse_mode": "HTML",
        "text": BOT_TEXTS["confirm"].format(code=row["code"]),
        "reply_markup": {"inline_keyboard": [[
            {"text": BOT_TEXTS["yes"], "callback_data": f"ok:{row['id']}"},
            {"text": BOT_TEXTS["no"], "callback_data": f"no:{row['id']}"},
        ]]},
    })


def _bot_callback(callback):
    sender, message = callback.get("from") or {}, callback.get("message") or {}
    match = re.fullmatch(r"(ok|no):(\d{1,15})", str(callback.get("data") or ""))

    def finish(text, alert="", buttons=None):
        bot_api("answerCallbackQuery", {"callback_query_id": callback.get("id"), "text": alert})
        if message.get("message_id"):
            payload = {"chat_id": (message.get("chat") or {}).get("id"), "message_id": message["message_id"],
                       "text": text, "parse_mode": "HTML"}
            if buttons:
                payload["reply_markup"] = buttons
            bot_api("editMessageText", payload)

    if not match or not str(sender.get("id", "")).isdigit():
        return finish(BOT_TEXTS["expired"])
    db = community.get_db()
    row = db.execute("SELECT * FROM tg_logins WHERE id = ?", (int(match.group(2)),)).fetchone()
    # Tasdiqni faqat “Start” bosgan kişining ōzi bera oladi
    if (row is None or row["status"] != "started" or row["tg_id"] != str(sender["id"])
            or time.time() - float(row["created_at"]) > TG_LINK_TTL):
        return finish(BOT_TEXTS["expired"])
    if match.group(1) == "no":
        db.execute("UPDATE tg_logins SET status = 'denied' WHERE id = ?", (row["id"],))
        db.commit()
        return finish(BOT_TEXTS["denied"])
    user = upsert_user("telegram", str(sender["id"]), _telegram_name(sender), "", _telegram_username(sender),
                       source=row["source"])
    if user["blocked"]:
        db.execute("UPDATE tg_logins SET status = 'blocked' WHERE id = ?", (row["id"],))
        db.commit()
        return finish(BOT_TEXTS["blocked"])
    db.execute("UPDATE tg_logins SET status = 'ok', user_id = ? WHERE id = ?", (user["id"], row["id"]))
    db.commit()
    moment = time.strftime("%d.%m.%Y %H:%M", time.gmtime(time.time() + 5 * 3600))
    return finish(BOT_TEXTS["done"].format(time=moment), "✅", _site_buttons(user["id"], sender))


@bp.post("/telegram/webhook")
def telegram_webhook():
    """Telegram bot yangiliklari. Faqat maxfiy sarlavha tōḡri bōlsa qabul qilinadi (CSRF tekşiruvi şu sababli yōq)."""
    sent = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
    if not bot_token() or not hmac.compare_digest(sent.encode("utf-8"), webhook_secret().encode("utf-8")):
        return error("forbidden", 403)
    update = request.get_json(silent=True)
    if isinstance(update, dict):
        try:
            if isinstance(update.get("callback_query"), dict):
                _bot_callback(update["callback_query"])
            elif isinstance(update.get("message"), dict):
                _bot_message(update["message"])
        except Exception as exc:  # Telegram xatoni qayta-qayta yubormasin — 200 qaytariladi
            current_app.logger.warning("Telegram webhook xatosi: %s", exc)
    return jsonify({"ok": True})


# ---------------------------------------------------------------- Google OAuth 2.0
def google_enabled():
    return bool(current_app.config.get("GOOGLE_CLIENT_ID") and current_app.config.get("GOOGLE_CLIENT_SECRET"))


def google_redirect_uri():
    base = current_app.config.get("SITE_URL")
    if base:
        return base.rstrip("/") + url_for("auth.google_callback")
    return url_for("auth.google_callback", _external=True)


def _b64url(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


@bp.get("/google")
def google_start():
    if not google_enabled():
        return error("google_disabled", 404)
    verifier = secrets.token_urlsafe(48)
    state = secrets.token_urlsafe(24)
    nonce = secrets.token_urlsafe(24)
    session["google_oauth"] = {
        "state": state,
        "nonce": nonce,
        "verifier": verifier,
        "next": safe_next(request.args.get("next")),
        "at": time.time(),
    }
    params = {
        "client_id": current_app.config["GOOGLE_CLIENT_ID"],
        "redirect_uri": google_redirect_uri(),
        "response_type": "code",
        "scope": "openid profile",
        "state": state,
        "nonce": nonce,
        "code_challenge": _b64url(hashlib.sha256(verifier.encode("ascii")).digest()),
        "code_challenge_method": "S256",
        "prompt": "select_account",
    }
    return redirect(f"{GOOGLE_AUTH_URL}?{urllib.parse.urlencode(params)}")


def exchange_google_code(code, verifier):
    """Kodni token’ga almaştiradi (to‘ḡridan-to‘ḡri Google bilan HTTPS orqali). Testlarda almaştiriladi."""
    body = urllib.parse.urlencode(
        {
            "code": code,
            "client_id": current_app.config["GOOGLE_CLIENT_ID"],
            "client_secret": current_app.config["GOOGLE_CLIENT_SECRET"],
            "redirect_uri": google_redirect_uri(),
            "grant_type": "authorization_code",
            "code_verifier": verifier,
        }
    ).encode("ascii")
    req = urllib.request.Request(
        GOOGLE_TOKEN_URL, data=body, headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    with urllib.request.urlopen(req, timeout=10) as reply:
        return json.loads(reply.read().decode("utf-8"))


def decode_id_token(id_token):
    """id_token’ning foydali qismi. Imzo alohida tekşirilmaydi: token Google’ning token endpointidan
    to‘ḡridan-to‘ḡri HTTPS orqali olingan (OpenID Connect Core 3.1.3.7, 6-band). Lekin iss, aud, exp va
    nonce majburiy tekşiriladi."""
    try:
        payload_part = id_token.split(".")[1]
        payload_part += "=" * (-len(payload_part) % 4)
        claims = json.loads(base64.urlsafe_b64decode(payload_part.encode("ascii")))
    except (AttributeError, IndexError, ValueError):
        return None
    return claims if isinstance(claims, dict) else None


def _login_failed(next_url):
    return redirect(safe_next(next_url) + "#login-error")


@bp.get("/google/callback")
def google_callback():
    if not google_enabled():
        return error("google_disabled", 404)
    pending = session.pop("google_oauth", None)
    if not isinstance(pending, dict):
        return _login_failed("/")
    next_url = pending.get("next", "/")
    state = request.args.get("state", "")
    if (
        not hmac.compare_digest(str(pending.get("state", "")), state)
        or time.time() - float(pending.get("at", 0)) > OAUTH_STATE_TTL
        or request.args.get("error")
        or not request.args.get("code")
    ):
        return _login_failed(next_url)
    try:
        tokens = exchange_google_code(request.args["code"], pending.get("verifier", ""))
    except (OSError, ValueError, urllib.error.HTTPError) as exc:
        current_app.logger.warning("Google token almaşinuvi işlamadi: %s", exc)
        return _login_failed(next_url)
    claims = decode_id_token(tokens.get("id_token", "") if isinstance(tokens, dict) else "")
    if (
        claims is None
        or claims.get("iss") not in GOOGLE_ISSUERS
        or claims.get("aud") != current_app.config["GOOGLE_CLIENT_ID"]
        or not isinstance(claims.get("exp"), (int, float))
        or claims["exp"] < time.time()
        or not hmac.compare_digest(str(claims.get("nonce", "")), str(pending.get("nonce", "")))
        or not str(claims.get("sub", "")).strip()
    ):
        return _login_failed(next_url)
    name = clean_name(claims.get("name")) or clean_name(claims.get("given_name")) or "Google"
    row = upsert_user("google", str(claims["sub"]), name, safe_avatar(claims.get("picture")))
    if row["blocked"]:
        record_event(row["id"], "blocked", "google")
        return _login_failed(next_url)
    login(row)
    return redirect(safe_next(next_url))


# ---------------------------------------------------------------- umumiy
def _admin_state(user):
    """(şu brauzerda admin sessiyasi bormi, saytda “🛡 Admin” tugmasini kōrsatiş kerakmi)."""
    import admin  # aylanma importdan qoçiş: admin.py auth’ni import qiladi

    active = admin.current_admin() is not None
    owner = user is not None and admin.enabled() and admin.is_owner(int(user["id"]))
    return active, active or owner


@bp.get("/me")
def me():
    username = bot_username() if bot_token() else ""
    user = current_user()
    admin_active, admin_link = _admin_state(user)
    response = jsonify(
        {
            "ok": True,
            "user": public_user(user),
            "providers": {
                "telegram": bool(username and bot_id()),
                "telegram_bot": bot_login_enabled(),
                "google": google_enabled(),
            },
            "admin": admin_active,
            "admin_link": admin_link,
            "telegram_bot": username,
            "telegram_bot_id": bot_id() if username else None,
        }
    )
    response.headers["Cache-Control"] = "no-store"
    return response


@bp.post("/logout")
def logout():
    uid = session.get("uid")
    if isinstance(uid, int):
        record_event(uid, "logout")
    admin_session = session.get("admin")
    session.clear()
    if admin_session:
        session["admin"] = admin_session
    security.rotate_csrf()
    return jsonify({"ok": True})


# ---------------------------------------------------------------- majburiy kiriş
# Kirmasdan ham oçiladigan manzillar: kiriş, sayt fayllari, Render tekşiruvi, PWA, maxfiylik siyosati
# (Google OAuth talab qiladi) va sertifikatni QR-kod orqali tekşiriş.
PUBLIC_ENDPOINTS = frozenset({
    "static", "root", "health", "web_manifest", "service_worker", "favicon", "privacy_page",
    "certificate_lookup", "certificate_page", "certificate_short", "certificate_svg",
    "robots_txt", "sitemap_xml",
})


def login_required_now():
    if not current_app.config.get("LOGIN_REQUIRED", True):
        return False
    # Birorta kiriş usuli işlamasa, sayt heç kimga oçilmay qolmasligi uçun qulf qōyilmaydi
    return bool(bot_id()) or google_enabled()


def require_login():
    endpoint = request.endpoint
    if endpoint is None or endpoint in PUBLIC_ENDPOINTS or endpoint.startswith(("auth.", "admin.")):
        return None  # admin paneli — alohida login/parol bilan (admin.py)
    if not login_required_now() or current_user() is not None:
        return None
    import seo

    if seo.is_verified_crawler():  # Google/Bing/Yandex — DNS orqali tekşirilgan; sayt qidiruvda topilsin
        return None
    if request.path.startswith("/api/") or request.path.endswith(".json"):
        return jsonify({"ok": False, "error": "login_required"}), 401
    from flask import render_template

    response = current_app.make_response(render_template("login.html"))
    response.headers["Cache-Control"] = "no-store"
    return response


def init_app(app):
    app.config.setdefault("LOGIN_REQUIRED", config.LOGIN_REQUIRED)
    app.config.setdefault("LOGIN_IDLE_MINUTES", config.LOGIN_IDLE_MINUTES)
    app.before_request(require_login)

    @app.context_processor
    def _auth_globals():
        # Sahifalarda “yopiq kontent” belgisi (Google paywall structured data) — faqat kiriş majburiy bōlsa
        return {"paywalled": login_required_now}
    app.config.setdefault("TELEGRAM_BOT_USERNAME", config.TELEGRAM_BOT_USERNAME)
    app.config.setdefault("TELEGRAM_BOT_LOGIN", config.TELEGRAM_BOT_LOGIN)
    app.config.setdefault("TELEGRAM_AUTH_MAX_AGE", config.TELEGRAM_AUTH_MAX_AGE)
    app.config.setdefault("GOOGLE_CLIENT_ID", config.GOOGLE_CLIENT_ID)
    app.config.setdefault("GOOGLE_CLIENT_SECRET", config.GOOGLE_CLIENT_SECRET)
    app.register_blueprint(bp)
