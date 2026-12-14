"""Yoş dasturçi — maktab ōquvçilari uçun dasturlaş bōyiça elektron ōquv qōllanma.

Har bir sahifa til prefiksi bilan oçiladi: /uz/…, /ru/…, /en/…
"""

import json
import os
import socket
from datetime import timedelta
from pathlib import Path

from flask import Flask, abort, g, jsonify, redirect, render_template, request, send_from_directory, url_for
from werkzeug.middleware.proxy_fix import ProxyFix

import admin
import auth
import beta
import community
import config
import exam
import materials
import progress
import security
import seo
from games import GAMES, GAMES_BY_SLUG
from i18n import DEFAULT_LANGUAGE, LANGUAGES, SHORT, pick, translate
from render import plain_text, render_markdown

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"

app = Flask(__name__)
app.config["JSON_AS_ASCII"] = False
# Sessiya (kiriş va CSRF token): imzolangan cookie, JavaScript ōqiy olmaydi (HttpOnly),
# boşqa saytlardan keladigan POST sōrovlarda yuborilmaydi (SameSite=Lax), HTTPS’da faqat şifrlangan (Secure).
app.config.update(
    SECRET_KEY=config.SECRET_KEY,
    SESSION_COOKIE_NAME="yd-session",
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=config.SESSION_COOKIE_SECURE,
    PERMANENT_SESSION_LIFETIME=timedelta(days=30),
    MAX_CONTENT_LENGTH=256 * 1024,  # katta sōrov tanasi bilan serverni bandlaşga qarşi
    CSRF_ENABLED=True,
    RATELIMIT_ENABLED=True,
    RATE_LIMIT_AUTH=config.RATE_LIMIT_AUTH,
    RATE_LIMIT_TG_CHECK=config.RATE_LIMIT_TG_CHECK,
    RATE_LIMIT_COMMENTS=config.RATE_LIMIT_COMMENTS,
    RATE_LIMIT_EXAM=config.RATE_LIMIT_EXAM,
    RATE_LIMIT_PROGRESS=60,  # ishlarni saqlaş: bir neça soniyada bir marta
    CSP_ALLOW_EVAL=config.CSP_ALLOW_EVAL,
)


class TrustedProxyFix:
    """Tunnel (Cloudflare Tunnel / ngrok) ortida tōḡri işlaş uçun.

    cloudflared va ngrok şu kompyuterda işlaydi va sōrovni 127.0.0.1 dan yuboradi.
    Faqat şunday sōrovlarda X-Forwarded-For/Proto/Host sarlavhalariga işonamiz — şunda
    request.remote_addr haqiqiy foydalanuvçi IP’si, request.scheme “https”, request.host esa
    taşqi domen bōladi. Lokal tarmoqdan (Wi-Fi) kelgan sōrovlardagi bunday sarlavhalar
    olib taşlanadi, şuning uçun IP’ni soxtalaştirib spamdan himoyani aylanib ōtib bōlmaydi.

    Bulutli serverda (Render, Railway) sayt faqat platforma proksisi orqali oçiladi — u yerda
    TRUST_PROXY=1 qōyiladi va proksi sarlavhalariga har doim işoniladi.
    """

    TRUSTED = {"127.0.0.1", "::1"}
    HEADERS = ("HTTP_X_FORWARDED_FOR", "HTTP_X_FORWARDED_PROTO", "HTTP_X_FORWARDED_HOST",
               "HTTP_X_FORWARDED_PORT", "HTTP_X_FORWARDED_PREFIX", "HTTP_CF_CONNECTING_IP",
               "HTTP_TRUE_CLIENT_IP", "HTTP_X_REAL_IP")
    # Haqiqiy foydalanuvçi IP’si: Cloudflare (Render ham Cloudflare ortida) → boşqa proksilar
    REAL_IP = ("HTTP_CF_CONNECTING_IP", "HTTP_TRUE_CLIENT_IP", "HTTP_X_REAL_IP")

    def __init__(self, wsgi_app, trust_all=None):
        self.plain = wsgi_app
        self.proxied = ProxyFix(wsgi_app, x_for=1, x_proto=1, x_host=1, x_port=1)
        if trust_all is None:
            trust_all = os.environ.get("TRUST_PROXY", "").strip().lower() in ("1", "true", "yes", "all")
        self.trust_all = trust_all

    def __call__(self, environ, start_response):
        if self.trust_all or environ.get("REMOTE_ADDR") in self.TRUSTED:
            real_ip = next((environ[key].strip() for key in self.REAL_IP if environ.get(key, "").strip()), None)
            if real_ip:
                environ["HTTP_X_FORWARDED_FOR"] = real_ip
            return self.proxied(environ, start_response)
        for header in self.HEADERS:
            environ.pop(header, None)
        return self.plain(environ, start_response)


app.wsgi_app = TrustedProxyFix(app.wsgi_app)


# ---------------------------------------------------------------- ma’lumotlar
def load_book():
    with (CONTENT / "book.json").open(encoding="utf-8") as book_file:
        book = json.load(book_file)
    lessons = []
    for chapter in book["chapters"]:
        chapter["lesson_list"] = []
        for position, lesson in enumerate(chapter["lessons"], start=1):
            item = {
                **lesson,
                "number": f"{chapter['number']}.{position}" if chapter["number"] else None,
                "chapter_id": chapter["id"],
                "chapter": chapter,
                "index": len(lessons),
                "key": f"{chapter['id']}/{lesson['slug']}",
            }
            lessons.append(item)
            chapter["lesson_list"].append(item)
    book["lessons"] = lessons
    return book


def load_grades():
    with (CONTENT / "grades.json").open(encoding="utf-8") as grades_file:
        return json.load(grades_file)


BOOK = load_book()
GRADES = load_grades()
LESSONS = {(lesson["chapter_id"], lesson["slug"]): lesson for lesson in BOOK["lessons"]}
LESSONS_BY_KEY = {lesson["key"]: lesson for lesson in BOOK["lessons"]}
CHAPTERS = {chapter["id"]: chapter for chapter in BOOK["chapters"]}
_render_cache = {}

# Kōrişlar, onlayn statistika, şarhlar, boḡlaniş va Telegram bot (/api/...)
community.init_app(app, LESSONS_BY_KEY)
# Xavfsizlik: CSRF, IP bōyiça limit, CSP va boşqa sarlavhalar (security.py)
security.init_app(app)
# Sinov rejimi: ?from=… manbalarini sanaş (kiriş oynasidan oldin), sōrovnoma /<til>/sorovnoma/ (beta.py)
beta.init_app(app)
# Kiriş: Telegram va Google (/auth/...)
auth.init_app(app)
# Foydalanuvçi ishlari akkauntda: tugatilgan darslar, yulduzlar, sozlamalar, oxirgi sahifa (/api/progress)
progress.init_app(app)
# Admin paneli: /admin/ (alohida login va parol, admin.py)
admin.init_app(app)
app.config.setdefault("SEO_CRAWLERS", config.SEO_CRAWLERS)
app.config.setdefault("GOOGLE_SITE_VERIFICATION", config.GOOGLE_SITE_VERIFICATION)
app.config.setdefault("YANDEX_VERIFICATION", config.YANDEX_VERIFICATION)


def lesson_source(lesson, lang):
    """(fayl yōli, haqiqiy til) — tarjima bōlmasa ōzbekça matn olinadi."""
    for candidate in (lang, DEFAULT_LANGUAGE):
        path = CONTENT / candidate / lesson["chapter_id"] / f"{lesson['slug']}.md"
        if path.is_file():
            return path, candidate
    abort(404)


def render_file(path, number, lang):
    stamp = path.stat().st_mtime
    key = (path, lang)
    cached = _render_cache.get(key)
    if cached and cached[0] == stamp:
        return cached[1]
    rendered = render_markdown(path.read_text(encoding="utf-8"), number, lang)
    _render_cache[key] = (stamp, rendered)
    return rendered


# ---------------------------------------------------------------- til
@app.url_value_preprocessor
def pull_language(_endpoint, values):
    g.lang = (values or {}).pop("lang", None)


@app.url_defaults
def add_language(endpoint, values):
    if "lang" not in values and app.url_map.is_endpoint_expecting(endpoint, "lang"):
        values["lang"] = g.get("lang") or DEFAULT_LANGUAGE


@app.before_request
def check_language():
    if g.get("lang") is not None and g.lang not in LANGUAGES:
        g.lang = None  # 404 sahifasidagi havolalar tōḡri tilga olib borsin
        abort(404)


def current_lang():
    lang = g.get("lang")
    return lang if lang in LANGUAGES else DEFAULT_LANGUAGE


# Yakuniy imtihon va sertifikat: /<til>/imtihon/, /<til>/sertifikat/<raqam>/, /sertifikat/<raqam>, /api/exam/...
app.config.setdefault("SITE_URL", config.SITE_URL)
exam.init_app(app, current_lang)


@app.context_processor
def inject_globals():
    lang = current_lang()

    def t(key, **values):
        return translate(lang, key, **values)

    def tr(value):
        return pick(value, lang)

    def lesson_url(lesson):
        return url_for("lesson_page", chapter_id=lesson["chapter_id"], slug=lesson["slug"])

    def switch_url(code):
        endpoint = request.endpoint
        args = dict(request.view_args or {})
        if not endpoint or endpoint in ("static", "root") or not app.url_map.is_endpoint_expecting(endpoint, "lang"):
            return url_for("home", lang=code)
        target = url_for(endpoint, lang=code, **args)
        return f"{target}?{request.query_string.decode()}" if request.query_string else target

    return {
        "lang": lang,
        "languages": LANGUAGES,
        "short_lang": SHORT,
        "t": t,
        "tr": tr,
        "book": BOOK,
        "games": GAMES,
        "games_by_slug": GAMES_BY_SLUG,
        "grades": GRADES,
        "lesson_url": lesson_url,
        "switch_url": switch_url,
        "js_strings": {key: translate(lang, key) for key in community.JS_KEYS},
        "contact_topics": community.TOPICS,
        "review_kinds": community.KINDS,
        "public_base": exam.public_base,
    }


# ---------------------------------------------------------------- sahifalar
@app.get("/")
def root():
    saved = request.cookies.get("yd-lang")
    if saved in LANGUAGES:
        return redirect(url_for("home", lang=saved))
    best = request.accept_languages.best_match(list(LANGUAGES)) or DEFAULT_LANGUAGE
    return redirect(url_for("home", lang=best if best in LANGUAGES else DEFAULT_LANGUAGE))


@app.get("/<lang>/")
def home():
    return render_template("home.html")


@app.get("/<lang>/kitob/")
def book_index():
    return render_template("book.html")


@app.get("/<lang>/kitob/<chapter_id>/")
def chapter_page(chapter_id):
    chapter = CHAPTERS.get(chapter_id)
    if chapter is None:
        abort(404)
    return render_template("chapter.html", chapter=chapter, current_chapter=chapter_id)


@app.get("/<lang>/kitob/<chapter_id>/<slug>/")
def lesson_page(chapter_id, slug):
    lesson = LESSONS.get((chapter_id, slug))
    if lesson is None:
        abort(404)
    lang = current_lang()
    path, content_lang = lesson_source(lesson, lang)
    body, toc = render_file(path, lesson["number"], lang)
    position = lesson["index"]
    previous = BOOK["lessons"][position - 1] if position > 0 else None
    following = BOOK["lessons"][position + 1] if position + 1 < len(BOOK["lessons"]) else None
    return render_template(
        "lesson.html",
        lesson=lesson,
        body=body,
        toc=toc,
        previous=previous,
        following=following,
        game=GAMES_BY_SLUG.get(lesson.get("game")),
        deeper=materials.for_lesson(lesson["key"], lang),
        current_chapter=chapter_id,
        translated=content_lang == lang,
    )


@app.get("/<lang>/oyinlar/")
def games_hub():
    related = {game["slug"]: [] for game in GAMES}
    for lesson in BOOK["lessons"]:
        if lesson.get("game") in related:
            related[lesson["game"]].append(lesson)
    groups = []
    for chapter in BOOK["chapters"]:
        chapter_games = [game for game in GAMES if game["chapter"] == chapter["id"] and not game.get("fun")]
        if chapter_games:
            groups.append({"chapter": chapter, "games": chapter_games})
    fun = [game for game in GAMES if game.get("fun")]
    return render_template("games.html", related=related, groups=groups, fun_games=fun)


@app.get("/<lang>/oyinlar/<slug>/")
def game_page(slug):
    game = GAMES_BY_SLUG.get(slug)
    if game is None:
        abort(404)
    related = [lesson for lesson in BOOK["lessons"] if lesson.get("game") == slug]
    return render_template(
        "game.html", game=game, related=related, next_topic=next_topic_for(game, related), next_game=next_game_for(game)
    )


def next_topic_for(game, related):
    """Ōyin tugagach ōtiladigan mavzu: ōyinga bog‘langan oxirgi darsdan keyingisi,
    bunday dars bōlmasa — ōyin bōlimidan keyingi bōlimning birinçi darsi."""
    lessons = BOOK["lessons"]
    if related:
        position = related[-1]["index"] + 1
        return lessons[position] if position < len(lessons) else None
    chapters = BOOK["chapters"]
    ids = [chapter["id"] for chapter in chapters]
    if game["chapter"] in ids:
        for chapter in chapters[ids.index(game["chapter"]) + 1:]:
            if chapter["lesson_list"]:
                return chapter["lesson_list"][0]
    return None


def next_game_for(game):
    """Katalogdagi keyingi ōyin (oxirgisidan keyin — birinçisi)."""
    position = GAMES.index(game)
    following = GAMES[(position + 1) % len(GAMES)]
    return following if following is not game else None


@app.get("/<lang>/sinflar/")
def grades_hub():
    return render_template("grades.html")


@app.get("/<lang>/sinflar/<int:number>/")
def grade_page(number):
    grade = next((item for item in GRADES if item["n"] == number), None)
    if grade is None:
        abort(404)
    lang = current_lang()
    body, toc = "", []
    for candidate in (lang, DEFAULT_LANGUAGE):
        path = CONTENT / candidate / "sinflar" / f"{number}.md"
        if path.is_file():
            body, toc = render_file(path, None, lang)
            break
    lessons = [LESSONS_BY_KEY[key] for key in grade["lessons"] if key in LESSONS_BY_KEY]
    grade_games = [GAMES_BY_SLUG[slug] for slug in grade["games"] if slug in GAMES_BY_SLUG]
    return render_template(
        "grade.html",
        grade=grade,
        body=body,
        toc=toc,
        grade_lessons=lessons,
        grade_games=grade_games,
        deeper=materials.for_grade(grade.get("level"), lang),
        previous_grade=number - 1 if number > 1 else None,
        next_grade=number + 1 if number < len(GRADES) else None,
    )


@app.get("/<lang>/fikrlar/")
def reviews_page():
    return render_template("reviews.html")


@app.get("/<lang>/qoshimcha-materiallar/")
def materials_page():
    """Qōşimça materiallar: video darslar, kitoblar, ōzbek va xorijiy olimlarning ilmiy işlari."""
    return render_template("materials.html", groups=materials.page_groups(), counts=materials.counts())


@app.get("/<lang>/maxfiylik/")
def privacy_page():
    """Maxfiylik siyosati (Google OAuth nashr qiliş uçun ham talab qilinadi)."""
    return render_template("privacy.html")


@app.get("/<lang>/qidiruv/")
def search_page():
    return render_template("search.html")


@app.get("/<lang>/qidiruv.json")
def search_index():
    lang = current_lang()
    entries = []
    for lesson in BOOK["lessons"]:
        path, _ = lesson_source(lesson, lang)
        entries.append(
            {
                "title": pick(lesson["title"], lang),
                "number": lesson["number"],
                "chapter": pick(lesson["chapter"]["title"], lang),
                "url": url_for("lesson_page", chapter_id=lesson["chapter_id"], slug=lesson["slug"]),
                "text": plain_text(path.read_text(encoding="utf-8"))[:6000],
            }
        )
    for grade in GRADES:
        entries.append(
            {
                "title": f"{translate(lang, 'grade_n', n=grade['n'])}: {pick(grade['title'], lang)}",
                "number": None,
                "chapter": translate(lang, "nav_grades"),
                "url": url_for("grade_page", number=grade["n"]),
                "text": " ".join(pick(grade["topics"], lang)),
            }
        )
    response = jsonify(entries)
    response.headers["Cache-Control"] = "public, max-age=300"
    return response


@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404


# ---------------------------------------------------------------- PWA (telefonga ilova sifatida ōrnatiş)
@app.get("/manifest.json")
def web_manifest():
    response = send_from_directory(app.static_folder, "manifest.json", mimetype="application/manifest+json")
    response.headers["Cache-Control"] = "public, max-age=3600"
    return response


@app.get("/service-worker.js")
def service_worker():
    # Ildiz manzildan beriladi — şunda service worker butun saytni (/uz/, /ru/, /en/) boşqaradi
    response = send_from_directory(app.static_folder, "service-worker.js", mimetype="text/javascript")
    response.headers["Cache-Control"] = "no-cache"
    return response


@app.get("/healthz")
def health():
    """Bulutli server (Render, Railway) sayt tirikligini şu manzil orqali tekşiradi.

    Baza turi (postgres/sqlite) va ulaniş holati ham kōrsatiladi — havola va parol emas.
    Baza işlamasa 503 qaytadi: Render buzuq versiyani işga tuşirmaydi.
    """
    try:
        db = community.get_db()
        db.execute("SELECT 1").fetchone()
        return {"ok": True, "db": db.kind}
    except Exception as error:  # noqa: BLE001 — sabab jurnalga yoziladi, foydalanuvçiga faqat tur
        app.logger.error("Baza bilan ulaniş xatosi: %s", error)
        return {"ok": False, "db": "error"}, 503


@app.get("/robots.txt")
def robots_txt():
    return seo.robots_txt()


@app.get("/sitemap.xml")
def sitemap_xml():
    return seo.sitemap_xml(BOOK, GRADES, GAMES, LANGUAGES)


@app.get("/favicon.ico")
def favicon():
    return send_from_directory(app.static_folder, "icons/favicon-32.png", mimetype="image/png")


# ---------------------------------------------------------------- işga tuşiriş
def lan_addresses():
    """Kompyuterning lokal tarmoqdagi IP manzillari (telefondan oçiş uçun)."""
    found = set()
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect(("10.255.255.255", 1))  # paket yuborilmaydi, faqat marşrut aniqlanadi
            found.add(probe.getsockname()[0])
    except OSError:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            found.add(info[4][0])
    except OSError:
        pass
    return sorted(ip for ip in found if not ip.startswith("127."))


def main():
    # HOST=0.0.0.0 (standart) — sayt lokal Wi-Fi tarmoqdagi telefon va planşetlardan ham oçiladi.
    # Faqat şu kompyuterda kerak bōlsa: HOST=127.0.0.1
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG") == "1"
    local_only = host in ("127.0.0.1", "localhost", "::1")
    if debug and not local_only:
        # Flask debugger tarmoqqa oçilsa, boşqa qurilmalar kod bajara oladi — xavfli
        print("⚠️  FLASK_DEBUG=1 faqat HOST=127.0.0.1 bilan işlaydi. Debugger ōçirildi.")
    print(f"\n  Yoş dasturçi işga tuşdi:\n    Şu kompyuterda:  http://127.0.0.1:{port}/")
    if not local_only:
        for ip in lan_addresses():
            print(f"    Telefon/planşetda (şu Wi-Fi tarmoḡida):  http://{ip}:{port}/")
    print()
    app.run(host=host, port=port, debug=debug, use_debugger=debug and local_only, use_reloader=debug and local_only)


if __name__ == "__main__":
    main()
