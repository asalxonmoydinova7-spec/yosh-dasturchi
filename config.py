"""Sayt sozlamalari.

Telegram bot ma’lumotlari loyiha ildizidagi `.env` faylidan (python-dotenv orqali) ōqiladi:

    TELEGRAM_BOT_TOKEN=123456:ABC...
    TELEGRAM_ADMIN_ID=123456789

`.env` fayli .gitignore’da — GitHub’ga çiqmaydi. Namuna: `.env.example`.
Token bōş bōlsa, xabarlar faqat bazaga yoziladi — Telegram’ga yuborilmaydi.
"""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent

try:
    from dotenv import load_dotenv
except ImportError:  # python-dotenv ōrnatilmagan bōlsa ham sayt işlayversin
    load_dotenv = None


def _load_dotenv_fallback(path):
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


if load_dotenv is not None:
    load_dotenv(ROOT / ".env")
else:
    _load_dotenv_fallback(ROOT / ".env")

# Eski nomlar (BOT_TOKEN, ADMIN_CHAT_ID) ham qōllab-quvvatlanadi
BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN") or os.environ.get("BOT_TOKEN", "")
ADMIN_CHAT_ID = os.environ.get("TELEGRAM_ADMIN_ID") or os.environ.get("ADMIN_CHAT_ID", "")

# Telegram API sōrovi uçun kutiş vaqti (soniya) — internet uzilsa sayt qotmasin
TELEGRAM_TIMEOUT = 5

# Taşqi doimiy baza (masalan, Neon PostgreSQL): postgresql://foydalanuvçi:parol@host/baza?sslmode=require
# Bulutli serverda şu bōlsa, ma’lumotlar server qayta işga tuşganda ham saqlanadi.
DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()

# DATABASE_URL bōlmasa — lokal SQLite bazasi: kōrişlar, onlayn foydalanuvçilar, şarhlar va xabarlar
DATABASE = os.environ.get("YD_DATABASE", str(ROOT / "data" / "site.db"))

# Foydalanuvçi oxirgi “yurak urişi”dan keyin neça soniya onlayn hisoblanadi
ONLINE_WINDOW = 75

# Saytning ommaviy manzili (masalan, https://yosh-dasturchi.onrender.com) — sertifikatdagi QR-kod va
# ijtimoiy tarmoqlarda ulaşiladigan havola rasmi (og:image) şu manzil bilan yoziladi.
# Bōş bōlsa, joriy sōrov manzili olinadi.
def _clean_site_url(value):
    """Faqat manzilning ōzi: “[https://x](https://x)”, qōştirnoq yoki bōş joy bilan kiritilsa ham tōḡri olinadi."""
    import re

    found = re.search(r"https?://[^\s\[\]()<>\"']+", value or "")
    return found.group(0).rstrip("/") if found else ""


SITE_URL = _clean_site_url(os.environ.get("SITE_URL", ""))

# Bitta IP manzildan şarh/xabar yuboriş oraliḡi (soniya) — spamdan himoya
POST_INTERVAL = 20


# ---------------------------------------------------------------- kiriş (login) va xavfsizlik
def _env_flag(name, default=False):
    value = os.environ.get(name)
    if value is None or not value.strip():
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


def _load_secret_key():
    """Sessiya cookie’sini imzolaş kaliti.

    Serverda SECRET_KEY muhit ōzgaruvçisi bilan beriladi (Render: generateValue). Lokal kompyuterda
    bōlmasa, tasodifiy kalit bir marta yaratilib data/.secret_key fayliga yoziladi (GitHub’ga çiqmaydi),
    şunda server qayta işga tuşganda ham foydalanuvçilar tizimdan çiqib ketmaydi.
    """
    value = os.environ.get("SECRET_KEY", "").strip()
    if value:
        return value
    import secrets

    path = ROOT / "data" / ".secret_key"
    try:
        if path.is_file():
            saved = path.read_text(encoding="utf-8").strip()
            if len(saved) >= 32:
                return saved
        path.parent.mkdir(parents=True, exist_ok=True)
        fresh = secrets.token_urlsafe(48)
        path.write_text(fresh, encoding="utf-8")
        return fresh
    except OSError:
        # Faylga yozib bōlmasa — faqat şu jarayon uçun (qayta işga tuşganda sessiyalar bekor bōladi)
        return secrets.token_urlsafe(48)


SECRET_KEY = _load_secret_key()

# Sessiya cookie’si faqat HTTPS orqali yuborilsin (Secure). Standart: SITE_URL https bilan boşlansa — yoqiq.
# Lokal Wi-Fi tarmoḡida (http://192.168...) işlaganda ōçiq qolişi kerak, aks holda kiriş işlamaydi.
SESSION_COOKIE_SECURE = _env_flag("SESSION_COOKIE_SECURE", SITE_URL.startswith("https://"))

# Telegram orqali kiriş: bot username (@siz). Bōş bōlsa, token orqali getMe bilan avtomatik aniqlanadi.
# Muhim: @BotFather → /setdomain orqali sayt domenini botga ulang, aks holda Telegram kiriş oynasi oçilmaydi.
TELEGRAM_BOT_USERNAME = os.environ.get("TELEGRAM_BOT_USERNAME", "").strip().lstrip("@")
# Telegram kiriş ma’lumotlari (auth_date) neça soniyadan keyin eskirgan hisoblanadi — qayta işlatişga qarşi
TELEGRAM_AUTH_MAX_AGE = int(os.environ.get("TELEGRAM_AUTH_MAX_AGE", "86400") or 86400)

# Google OAuth 2.0: https://console.cloud.google.com/apis/credentials → OAuth client ID (Web application)
# Authorized redirect URI: <SITE_URL>/auth/google/callback
GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID", "").strip()
GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET", "").strip()

# Saytni faqat kirgan foydalanuvçilar kōradi (Telegram yoki Google). Kiriş usullari sozlanmagan bōlsa,
# heç kim qulflanib qolmasligi uçun avtomatik ōçadi. Ōçiriş: LOGIN_REQUIRED=0
LOGIN_REQUIRED = _env_flag("LOGIN_REQUIRED", True)
# Har bir yangi taşrifda kiriş oynasi (Telegram / Google) qayta çiqadi: brauzer yopilganda yoki şunça daqiqa
# heç bir sahifa oçilmasa, kiriş tugaydi. Ōquvçi natijalari akkauntda qoladi va qayta kirganda tiklanadi.
# 0 — faqat brauzer yopilganda tugaydi.
LOGIN_IDLE_MINUTES = int(os.environ.get("LOGIN_IDLE_MINUTES", "30") or 0)
# Qidiruv botlari (Google, Bing, Yandex) DNS orqali tekşirilib, sahifa mazmunini kirişsiz kōradi —
# sayt qidiruvda topiladi (seo.py). Ōçiriş: SEO_CRAWLERS=0
SEO_CRAWLERS = _env_flag("SEO_CRAWLERS", True)
# Google Search Console va Yandex Webmaster: “HTML-teg” usulidagi tasdiqlaş kodi (faqat content="..." qiymati)
GOOGLE_SITE_VERIFICATION = os.environ.get("GOOGLE_SITE_VERIFICATION", "").strip()
YANDEX_VERIFICATION = os.environ.get("YANDEX_VERIFICATION", "").strip()

# Admin paneli (/admin/): login va parol XEŞI. Parolning ōzi heç qayerda saqlanmaydi.
# Xeş yaratiş: python tools/admin_password.py  → çiqqan ikki qatorni .env ga yoki Render panelidagi
# Environment bōlimiga qōying. Ikkalasi ham bōlmasa, admin paneli ōçiq (/admin/ — 404).
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "").strip()
ADMIN_PASSWORD_HASH = os.environ.get("ADMIN_PASSWORD_HASH", "").strip()
# Admin sessiyasi: şunça daqiqa harakatsizlikdan keyin, yoki kirgandan 8 soat ōtgaç qayta login sōraladi
ADMIN_IDLE_MINUTES = int(os.environ.get("ADMIN_IDLE_MINUTES", "30") or 30)
ADMIN_MAX_HOURS = 8
# Login sahifasiga bitta IP’dan daqiqasiga neça urinişga ruxsat (parolni terib topişga qarşi)
RATE_LIMIT_ADMIN = int(os.environ.get("RATE_LIMIT_ADMIN", "5") or 5)

# Bitta IP’dan daqiqasiga ruxsat etilgan sōrovlar (DDoS va spamga qarşi).
# Imtihon uçun limit kattaroq: bitta maktab sinfi (30 ōquvçi) odatda bitta IP ortida bōladi.
RATE_LIMIT_AUTH = int(os.environ.get("RATE_LIMIT_AUTH", "15") or 15)
RATE_LIMIT_COMMENTS = int(os.environ.get("RATE_LIMIT_COMMENTS", "10") or 10)
RATE_LIMIT_EXAM = int(os.environ.get("RATE_LIMIT_EXAM", "30") or 30)

# Content-Security-Policy’da 'unsafe-eval': Pyodide (brauzerdagi Python) va Mermaid uçun kerak bōlişi mumkin.
# Kod işga tuşiriş tekşirilgandan keyin CSP_ALLOW_EVAL=0 qilib qattiqlaştirsa bōladi.
CSP_ALLOW_EVAL = _env_flag("CSP_ALLOW_EVAL", True)

# Sinov (beta) rejimi: sayt tepasida “🧪 Sinov rejimi — sōrovnomada fikringizni qoldiring” çizigi.
# Saytni rasman işga tuşirganda Render → Environment’da BETA_MODE=0 qiling.
BETA_MODE = _env_flag("BETA_MODE", True)

# Bot orqali Telegram kirişi (telefon raqamsiz): kutiş sōrovlari limiti (IP, daqiqasiga)
RATE_LIMIT_TG_CHECK = int(os.environ.get("RATE_LIMIT_TG_CHECK", "60"))
# Telegram kirişi bot orqali (1) yoki faqat Telegram’ning rasmiy oynasi — telefon raqam bilan (0)
TELEGRAM_BOT_LOGIN = _env_flag("TELEGRAM_BOT_LOGIN", True)
