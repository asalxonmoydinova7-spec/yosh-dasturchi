"""Sayt xavfsizligi: CSRF, IP bōyiça sōrovlar limiti, matnni tozalaş va xavfsizlik sarlavhalari.

- CSRF: har bir brauzer sessiyasida tasodifiy token. U imzolangan sessiya cookie’sida (HttpOnly) saqlanadi,
  nusxasi esa JavaScript ōqiy oladigan “yd-csrf” cookie’sida beriladi. Har bir POST sōrovda token
  “X-CSRF-Token” sarlavhasida (yoki forma/JSON’dagi “csrf_token” maydonida) qaytarilişi şart.
  Boşqa sayt bu cookie’ni ōqiy olmaydi — demak, uning nomidan sōrov yubora olmaydi.
- Rate limiting: kiriş (/auth/*), şarh/xabar va imtihon endpointlariga IP bōyiça daqiqalik limit.
- Sanitizatsiya: foydalanuvçi matnidan HTML teglar va boşqaruv belgilari olib taşlanadi.
  Asosiy himoya baribir çiqişda: Jinja avtomatik ekranlaydi, JavaScript faqat textContent işlatadi.
- Sarlavhalar: CSP (nonce bilan), X-Frame-Options, X-Content-Type-Options, Referrer-Policy va b.
"""

import hmac
import re
import secrets
import threading
import time
import unicodedata
from collections import deque

from flask import current_app, g, jsonify, redirect, request, session, url_for

CSRF_COOKIE = "yd-csrf"
CSRF_HEADER = "X-CSRF-Token"
SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS", "TRACE"})


# ---------------------------------------------------------------- matnni tozalaş (XSS’ga qarşi)
# Matni bilan birga olib taşlanadigan xavfli bloklar
_DANGEROUS_BLOCK_RE = re.compile(
    r"<\s*(script|style|iframe|object|embed|noscript|template|svg|math)\b[^>]*>.*?<\s*/\s*\1\s*>",
    re.IGNORECASE | re.DOTALL,
)
_COMMENT_RE = re.compile(r"<!--.*?(-->|$)", re.DOTALL)
_TAG_RE = re.compile(r"<\s*/?\s*([A-Za-z][A-Za-z0-9:-]*)([^<>]*)>")
_EVENT_ATTR_RE = re.compile(r"\bon[a-z]+\s*=", re.IGNORECASE)
# HTML va SVG elementlari. “vector<int>” yoki “x<y and y>z” kabi kod parçalari teg emas — ular saqlanadi.
HTML_TAGS = frozenset(
    """a abbr address area article aside audio b base bdi bdo blockquote body br button canvas caption cite
    code col colgroup data datalist dd del details dfn dialog div dl dt em embed fieldset figcaption figure
    font footer form frame frameset h1 h2 h3 h4 h5 h6 head header hgroup hr html i iframe img input ins kbd
    label legend li link main map mark marquee math menu meta meter nav noscript object ol optgroup option
    output p param picture plaintext pre progress q rp rt ruby s samp script search section select slot small
    source span strike strong style sub summary sup svg table tbody td template textarea tfoot th thead time
    title tr track tt u ul var video wbr xmp animate animatemotion animatetransform circle clippath defs
    ellipse feimage filter foreignobject g image line lineargradient marker mask path pattern polygon
    polyline radialgradient rect set stop symbol text textpath tspan use view""".split()
)


def _strip_tag(match):
    name = match.group(1).lower()
    attrs = match.group(2)
    # Ma’lum HTML/SVG teg, maxsus element (custom-element) yoki hodisa atributi (onclick=…) bōlsa — olib taşlanadi
    if name in HTML_TAGS or "-" in name or _EVENT_ATTR_RE.search(attrs):
        return ""
    return match.group(0)


def strip_tags(text):
    text = _DANGEROUS_BLOCK_RE.sub("", text)
    text = _COMMENT_RE.sub("", text)
    previous = None
    while previous != text:  # “<scr<script>ipt>” kabi ichma-ich urinişlar uçun takrorlanadi
        previous = text
        text = _TAG_RE.sub(_strip_tag, text)
    return text


def clean_text(value, limit, multiline=True):
    """Foydalanuvçi matni: NFC, boşqaruv belgilarisiz, HTML teglarsiz, uzunligi çeklangan."""
    text = unicodedata.normalize("NFC", str(value or "")).replace("\r\n", "\n").replace("\r", "\n")
    allowed = "\n\t" if multiline else ""
    text = "".join(ch for ch in text if ch in allowed or unicodedata.category(ch)[0] != "C")
    text = strip_tags(text)
    if not multiline:
        text = re.sub(r"\s+", " ", text)
    else:
        text = re.sub(r"\n{4,}", "\n\n\n", text)
    return text.strip()[:limit]


# ---------------------------------------------------------------- IP bōyiça sōrovlar limiti
class RateLimiter:
    """Sirpanuvçi oyna: (guruh, IP) uçun oxirgi `window` soniyadagi sōrovlar soni.

    Xotirada saqlanadi — bitta gunicorn jarayoni (gunicorn.conf.py: workers=1) uçun aniq.
    Bir neça jarayonda har biri ōz hisobini yuritadi (limit amalda jarayonlar soniga kōpayadi).
    """

    def __init__(self, max_keys=20000):
        self._hits = {}
        self._lock = threading.Lock()
        self._max_keys = max_keys

    def hit(self, bucket, key, limit, window):
        """(ruxsat, qayta urinişgaça soniya)."""
        moment = time.monotonic()
        with self._lock:
            stamps = self._hits.setdefault((bucket, key), deque())
            while stamps and moment - stamps[0] >= window:
                stamps.popleft()
            if len(stamps) >= limit:
                return False, max(1, int(window - (moment - stamps[0])) + 1)
            stamps.append(moment)
            if len(self._hits) > self._max_keys:
                self._prune(moment, window)
        return True, 0

    def _prune(self, moment, window):
        for item in [item for item, stamps in self._hits.items() if not stamps or moment - stamps[-1] >= window]:
            del self._hits[item]

    def reset(self):
        with self._lock:
            self._hits.clear()


limiter = RateLimiter()

# (usul, yōl regex’i, guruh, config kaliti). Limit — daqiqasiga.
RATE_RULES = (
    ("POST", re.compile(r"^/admin/login/?$"), "admin_login", "RATE_LIMIT_ADMIN"),
    # Telegram serveri (webhook) cheklanmaydi; bot orqali kirişni kutiş (har 2.5 soniyada) — alohida limit
    ("POST", re.compile(r"^/auth/telegram/check$"), "tg_check", "RATE_LIMIT_TG_CHECK"),
    (None, re.compile(r"^/auth/(?!telegram/webhook$)"), "auth", "RATE_LIMIT_AUTH"),
    ("POST", re.compile(r"^/api/(reviews|contact)$"), "comments", "RATE_LIMIT_COMMENTS"),
    ("POST", re.compile(r"^/[a-z]{2}/sorovnoma/$"), "comments", "RATE_LIMIT_COMMENTS"),
    ("POST", re.compile(r"^/api/exam/(start|[A-Za-z0-9_-]+/submit)$"), "exam", "RATE_LIMIT_EXAM"),
    ("POST", re.compile(r"^/api/progress$"), "progress", "RATE_LIMIT_PROGRESS"),
)
RATE_WINDOW = 60


def check_rate_limit():
    if not current_app.config.get("RATELIMIT_ENABLED", True):
        return None
    path = request.path
    for method, pattern, bucket, config_key in RATE_RULES:
        if method and request.method != method:
            continue
        if not pattern.match(path):
            continue
        limit = int(current_app.config.get(config_key, 10))
        if limit <= 0:
            return None
        allowed, retry_after = limiter.hit(bucket, request.remote_addr or "?", limit, RATE_WINDOW)
        if not allowed:
            if bucket == "admin_login":
                return redirect(url_for("admin.login", why="wait"))
            response = jsonify({"ok": False, "error": "too_many", "retry_after": retry_after})
            response.status_code = 429
            response.headers["Retry-After"] = str(retry_after)
            return response
        return None
    return None


# ---------------------------------------------------------------- CSRF
def csrf_token():
    token = session.get("csrf")
    if not token:
        token = secrets.token_urlsafe(32)
        session["csrf"] = token
    return token


def rotate_csrf():
    """Kirişdan keyin yangi token (sessiya fiksatsiyasiga qarşi)."""
    session["csrf"] = secrets.token_urlsafe(32)
    return session["csrf"]


def _sent_csrf():
    sent = request.headers.get(CSRF_HEADER)
    if sent:
        return sent
    if request.form:
        return request.form.get("csrf_token", "")
    data = request.get_json(silent=True)
    if isinstance(data, dict):
        return str(data.get("csrf_token", ""))
    return ""


# Brauzerdan emas, Telegram serveridan keladi — maxfiy sarlavha bilan tekşiriladi (auth.telegram_webhook)
CSRF_EXEMPT = frozenset({"auth.telegram_webhook"})


def check_csrf():
    if request.method in SAFE_METHODS or not current_app.config.get("CSRF_ENABLED", True):
        return None
    if request.endpoint in CSRF_EXEMPT:
        return None
    expected = session.get("csrf", "")
    sent = _sent_csrf()
    if not expected or not sent or not hmac.compare_digest(str(expected), str(sent)):
        if request.endpoint == "admin.login":  # oddiy HTML forma: tuşunarli xabar bilan qayta oçiladi
            return redirect(url_for("admin.login", why="expired", next=request.args.get("next") or None))
        return jsonify({"ok": False, "error": "csrf"}), 403
    return None


# ---------------------------------------------------------------- xavfsizlik sarlavhalari
def csp_nonce():
    nonce = g.get("csp_nonce")
    if nonce is None:
        nonce = g.csp_nonce = secrets.token_urlsafe(18)
    return nonce


CDN_SCRIPTS = "https://cdnjs.cloudflare.com https://cdn.jsdelivr.net https://telegram.org"
CDN_STYLES = "https://fonts.googleapis.com https://cdnjs.cloudflare.com"


def content_security_policy(nonce, allow_eval=True):
    script = f"'self' 'nonce-{nonce}' 'wasm-unsafe-eval' {CDN_SCRIPTS}"
    if allow_eval:
        script += " 'unsafe-eval'"
    directives = (
        "default-src 'self'",
        f"script-src {script}",
        # Inline style atributlari (style="--depth:2") va Mermaid SVG uslublari uçun 'unsafe-inline' kerak
        f"style-src 'self' 'unsafe-inline' {CDN_STYLES}",
        "font-src 'self' data: https://fonts.gstatic.com",
        # Avatarlar: Telegram (t.me) va Google (googleusercontent.com) — faqat https
        "img-src 'self' data: blob: https:",
        "connect-src 'self' https://wandbox.org https://cdn.jsdelivr.net https://cdnjs.cloudflare.com "
        "https://fonts.googleapis.com https://fonts.gstatic.com",
        # Telegram kiriş oynasi va qōşimça materiallardagi video (faqat youtube-nocookie.com pleyeri)
        "frame-src https://oauth.telegram.org https://www.youtube-nocookie.com",
        "worker-src 'self' blob:",
        "manifest-src 'self'",
        "media-src 'self'",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'self'",
        "frame-ancestors 'none'",
    )
    return "; ".join(directives)


def apply_security_headers(response):
    headers = response.headers
    headers.setdefault("X-Frame-Options", "DENY")
    headers.setdefault("X-Content-Type-Options", "nosniff")
    headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=(), usb=()")
    # Telegram kiriş oynasi (popup) ota sahifa bilan postMessage orqali boḡlanadi — “allow-popups” şart
    headers.setdefault("Cross-Origin-Opener-Policy", "same-origin-allow-popups")
    headers.setdefault(
        "Content-Security-Policy",
        content_security_policy(csp_nonce(), current_app.config.get("CSP_ALLOW_EVAL", True)),
    )
    if request.is_secure:
        headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    return response


def _sync_csrf_cookie(response):
    """JavaScript ōqiy oladigan nusxa: token ōzgarganda (yoki yōq bōlsa) yangilanadi."""
    token = session.get("csrf")
    if token and request.cookies.get(CSRF_COOKIE) != token:
        response.set_cookie(
            CSRF_COOKIE,
            token,
            max_age=int(current_app.permanent_session_lifetime.total_seconds()),
            secure=current_app.config.get("SESSION_COOKIE_SECURE", False),
            httponly=False,  # ataylab: JS uni X-CSRF-Token sarlavhasiga qōyadi
            samesite="Lax",
            path="/",
        )
    return response


def init_app(app):
    @app.before_request
    def _security_before():
        if request.endpoint == "static":
            return None
        limited = check_rate_limit()
        if limited is not None:
            return limited
        csrf_token()  # har bir sessiyada token bōlsin
        return check_csrf()

    @app.after_request
    def _security_after(response):
        if request.endpoint != "static":
            _sync_csrf_cookie(response)
        return apply_security_headers(response)

    @app.context_processor
    def _security_globals():
        return {"csp_nonce": csp_nonce, "csrf_token": csrf_token}
