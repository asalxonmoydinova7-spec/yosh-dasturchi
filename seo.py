"""Qidiruv tizimlari (Google, Bing, Yandex): sayt kiriş bilan yopiq bōlsa ham qidiruvda topilsin.

Google ruxsat bergan “yopiq kontent” (paywall) usuli:
https://developers.google.com/search/docs/appearance/structured-data/paywalled-content
- Haqiqiy qidiruv boti sahifa mazmunini kōradi; odamlar esa kiriş sahifasini kōradi.
- Sahifalarda isAccessibleForFree: false belgisi (JSON-LD, templates/base.html) — bu “cloaking” emas.
- Botni faqat User-Agent bilan emas, teskari va tōḡri DNS orqali tekşiramiz: IP → xost nomi
  (masalan, crawl-66-249-66-1.googlebot.com) → yana IP. Aks holda har kim “Googlebot” deb yozib
  saytni kirişsiz ōqiy olardi.

Shuningdek: /robots.txt va /sitemap.xml (uç tildagi barça sahifalar, hreflang bilan).
"""

import ipaddress
import re
import socket
import threading
import time
from xml.sax.saxutils import escape

from flask import current_app, request, url_for

CRAWLER_UA_RE = re.compile(
    r"Googlebot|Google-InspectionTool|GoogleOther|Storebot-Google|bingbot|BingPreview|YandexBot|"
    r"YandexMobileBot|YandexAccessibilityBot|YandexRenderResourcesBot",
    re.IGNORECASE,
)
# Teskari DNS natijasi şu domenlardan biri bilan tugaşi kerak (qidiruv tizimlarining rasmiy yōriqnomalari)
CRAWLER_DOMAINS = (".googlebot.com", ".google.com", ".search.msn.com", ".yandex.ru", ".yandex.net", ".yandex.com")
CACHE_TTL = 24 * 3600
CACHE_MAX = 10000

_cache = {}
_cache_lock = threading.Lock()


def _resolve(ip):
    """IP → xost nomi → IP’lar. Xost nomi rasmiy domenda bōlib, IP’ga qaytsa — haqiqiy bot."""
    try:
        host = socket.gethostbyaddr(ip)[0].lower().rstrip(".")
    except (OSError, UnicodeError):
        return False
    if not host.endswith(CRAWLER_DOMAINS):
        return False
    try:
        addresses = {info[4][0] for info in socket.getaddrinfo(host, None)}
    except (OSError, UnicodeError):
        return False
    try:
        wanted = ipaddress.ip_address(ip)
        return any(ipaddress.ip_address(address.split("%")[0]) == wanted for address in addresses)
    except ValueError:
        return False


def is_verified_crawler():
    if not current_app.config.get("SEO_CRAWLERS", True):
        return False
    agent = request.headers.get("User-Agent", "")
    if not CRAWLER_UA_RE.search(agent):
        return False  # oddiy foydalanuvçilar uçun DNS sōrovi umuman qilinmaydi
    ip = request.remote_addr or ""
    moment = time.time()
    with _cache_lock:
        cached = _cache.get(ip)
        if cached and cached[1] > moment:
            return cached[0]
    verified = _resolve(ip)
    with _cache_lock:
        if len(_cache) >= CACHE_MAX:
            _cache.clear()
        _cache[ip] = (verified, moment + CACHE_TTL)
    return verified


def clear_cache():
    with _cache_lock:
        _cache.clear()


# ---------------------------------------------------------------- robots.txt va sitemap.xml
def site_base():
    import exam

    return exam.public_base()


def robots_txt():
    body = "\n".join(
        (
            "User-agent: *",
            "Allow: /",
            "Disallow: /api/",
            "Disallow: /auth/",
            "",
            f"Sitemap: {site_base()}{url_for('sitemap_xml')}",
            "",
        )
    )
    response = current_app.response_class(body, mimetype="text/plain")
    response.headers["Cache-Control"] = "public, max-age=3600"
    return response


def sitemap_pages(book, grades, games, languages):
    """(endpoint, argumentlar) — har biri uç tilda chiqadi."""
    pages = [("home", {}), ("book_index", {}), ("games_hub", {}), ("grades_hub", {}), ("exam_hub", {}),
             ("reviews_page", {}), ("privacy_page", {}), ("materials_page", {})]
    pages += [("chapter_page", {"chapter_id": chapter["id"]}) for chapter in book["chapters"]]
    pages += [("lesson_page", {"chapter_id": lesson["chapter_id"], "slug": lesson["slug"]}) for lesson in book["lessons"]]
    pages += [("grade_page", {"number": grade["n"]}) for grade in grades]
    pages += [("game_page", {"slug": game["slug"]}) for game in games]
    return pages


def sitemap_xml(book, grades, games, languages):
    base = site_base()
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for endpoint, args in sitemap_pages(book, grades, games, languages):
        urls = {code: base + url_for(endpoint, lang=code, **args) for code in languages}
        alternates = "".join(
            f'<xhtml:link rel="alternate" hreflang="{code}" href="{escape(href)}"/>' for code, href in urls.items()
        )
        for href in urls.values():
            lines.append(f"<url><loc>{escape(href)}</loc>{alternates}</url>")
    lines.append("</urlset>")
    response = current_app.response_class("\n".join(lines), mimetype="application/xml")
    response.headers["Cache-Control"] = "public, max-age=3600"
    return response
