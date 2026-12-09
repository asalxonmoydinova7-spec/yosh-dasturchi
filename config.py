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
