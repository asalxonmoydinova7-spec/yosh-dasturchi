import json
import os
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import app  # noqa: E402
from games import GAMES  # noqa: E402
from i18n import LANGUAGES, UI  # noqa: E402
from render import plain_text, render_markdown  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
JS = ROOT / "static" / "js"

from flask.testing import FlaskClient  # noqa: E402


class CsrfClient(FlaskClient):
    """Brauzerdagi JS kabi: POST sōrovlarga “yd-csrf” cookie’sidagi tokenni X-CSRF-Token sarlavhasida qōşadi."""

    def open(self, *args, **kwargs):
        method = (kwargs.get("method") or "GET").upper()
        if method not in ("GET", "HEAD", "OPTIONS"):
            cookie = self.get_cookie("yd-csrf")
            if cookie is None:
                super().open("/manifest.json")
                cookie = self.get_cookie("yd-csrf")
            headers = dict(kwargs.pop("headers", None) or {})
            headers.setdefault("X-CSRF-Token", cookie.value if cookie else "")
            kwargs["headers"] = headers
        return super().open(*args, **kwargs)


app.app.test_client_class = CsrfClient
# Testlar ketma-ket kōp sōrov yuboradi — IP limiti alohida testda tekşiriladi
app.app.config["RATELIMIT_ENABLED"] = False
# Sayt mazmuni testlari kirişsiz; majburiy kiriş test_security.py’da alohida tekşiriladi
app.app.config["LOGIN_REQUIRED"] = False


class LanguageTests(unittest.TestCase):
    def setUp(self):
        app.app.config.update(TESTING=True)
        self.client = app.app.test_client()

    def test_root_redirects_to_language(self):
        self.assertEqual(self.client.get("/").headers["Location"], "/uz/")
        self.client.set_cookie("yd-lang", "ru")
        self.assertEqual(self.client.get("/").headers["Location"], "/ru/")

    def test_every_language_has_every_ui_key(self):
        for lang in LANGUAGES:
            self.assertEqual(set(UI[lang]) ^ set(UI["uz"]), set(), lang)

    def test_pages_are_translated(self):
        expected = {"uz": "Kitob boblari", "ru": "Главы учебника", "en": "Chapters"}
        for lang, text in expected.items():
            with self.subTest(lang=lang):
                html = self.client.get(f"/{lang}/").get_data(as_text=True)
                self.assertIn(f'<html lang="{lang}"', html)
                self.assertIn(text, html)

    def test_language_switcher_keeps_the_same_page(self):
        html = self.client.get("/ru/kitob/04-sikllar/for-sikli/").get_data(as_text=True)
        self.assertIn('href="/uz/kitob/04-sikllar/for-sikli/"', html)
        self.assertIn('href="/en/kitob/04-sikllar/for-sikli/"', html)
        html = self.client.get("/en/qidiruv/?q=loop").get_data(as_text=True)
        self.assertIn('href="/uz/qidiruv/?q=loop"', html)

    def test_every_lesson_is_translated(self):
        for lesson in app.BOOK["lessons"]:
            for lang in LANGUAGES:
                path = ROOT / "content" / lang / lesson["chapter_id"] / f"{lesson['slug']}.md"
                with self.subTest(lang=lang, lesson=lesson["slug"]):
                    self.assertTrue(path.is_file(), path)

    def test_translated_lessons_keep_the_same_widgets_and_quizzes(self):
        for lesson in app.BOOK["lessons"]:
            sources = {
                lang: (ROOT / "content" / lang / lesson["chapter_id"] / f"{lesson['slug']}.md").read_text(encoding="utf-8")
                for lang in LANGUAGES
            }
            widgets = {lang: re.findall(r"^:::\s*widget\s+([\w-]+)", text, re.M) for lang, text in sources.items()}
            quizzes = {lang: len(re.findall(r"^\? ", text, re.M)) for lang, text in sources.items()}
            with self.subTest(lesson=lesson["slug"]):
                self.assertEqual(widgets["ru"], widgets["uz"])
                self.assertEqual(widgets["en"], widgets["uz"])
                self.assertEqual(quizzes["ru"], quizzes["uz"])
                self.assertEqual(quizzes["en"], quizzes["uz"])

    def test_unknown_language_is_404(self):
        self.assertEqual(self.client.get("/de/").status_code, 404)


class PageTests(unittest.TestCase):
    def setUp(self):
        app.app.config.update(TESTING=True)
        self.client = app.app.test_client()

    def test_every_page_opens_in_every_language(self):
        routes = ["/", "/kitob/", "/oyinlar/", "/sinflar/", "/qidiruv/?q=x"]
        routes += [f"/kitob/{c['id']}/" for c in app.BOOK["chapters"]]
        routes += [f"/kitob/{l['chapter_id']}/{l['slug']}/" for l in app.BOOK["lessons"]]
        routes += [f"/oyinlar/{g['slug']}/" for g in GAMES]
        routes += [f"/sinflar/{g['n']}/" for g in app.GRADES]
        for lang in LANGUAGES:
            for route in routes:
                with self.subTest(url=f"/{lang}{route}"):
                    response = self.client.get(f"/{lang}{route}")
                    self.assertEqual(response.status_code, 200)
                    html = response.get_data(as_text=True)
                    for leftover in (":::", "YDBLOCK", "```"):
                        self.assertNotIn(leftover, html)

    def test_lesson_numbering_and_game_banner(self):
        html = self.client.get("/en/kitob/04-sikllar/for-sikli/").get_data(as_text=True)
        self.assertIn('<span class="sec-num">4.1</span>', html)
        self.assertIn('<span class="sec-num">4.1.1</span>', html)
        self.assertIn('href="/en/oyinlar/range/"', html)
        self.assertNotIn("translation-notice", html)

    def test_widgets_used_in_content_exist(self):
        source = (JS / "widgets.js").read_text(encoding="utf-8")
        defined = {a or b for a, b in re.findall(r'WIDGETS(?:\["([\w-]+)"\]|\.(\w+)) = ', source)}
        used = set()
        for path in (ROOT / "content").rglob("*.md"):
            used.update(re.findall(r"^:::\s*widget\s+([\w-]+)", path.read_text(encoding="utf-8"), re.M))
        self.assertEqual(used - defined, set())

    def test_search_index_per_language(self):
        for lang in LANGUAGES:
            entries = self.client.get(f"/{lang}/qidiruv.json").get_json()
            self.assertEqual(len(entries), len(app.BOOK["lessons"]) + len(app.GRADES))
            self.assertTrue(all(entry["url"].startswith(f"/{lang}/") for entry in entries))

    def test_unknown_pages_return_404(self):
        for route in ("/uz/kitob/yoq/", "/ru/kitob/01-algoritmlar/yoq/", "/en/oyinlar/yoq/", "/uz/sinflar/12/"):
            with self.subTest(route=route):
                self.assertEqual(self.client.get(route).status_code, 404)


class GradeTests(unittest.TestCase):
    def setUp(self):
        app.app.config.update(TESTING=True)
        self.client = app.app.test_client()

    def test_grades_cover_one_to_eleven(self):
        self.assertEqual([grade["n"] for grade in app.GRADES], list(range(1, 12)))

    def test_grade_content_exists_and_links_are_valid(self):
        game_slugs = {game["slug"] for game in GAMES}
        for grade in app.GRADES:
            self.assertTrue(set(grade["games"]) <= game_slugs, grade["n"])
            self.assertTrue(set(grade["lessons"]) <= set(app.LESSONS_BY_KEY), grade["n"])
            for lang in LANGUAGES:
                self.assertTrue((ROOT / "content" / lang / "sinflar" / f"{grade['n']}.md").is_file())
                self.assertEqual(len(grade["topics"][lang]), len(grade["topics"]["uz"]))

    def test_home_has_grades_section_at_the_bottom(self):
        html = self.client.get("/uz/").get_data(as_text=True)
        self.assertIn('id="sinflar"', html)
        self.assertGreater(html.index('id="sinflar"'), html.index("mini-games"))
        for n in range(1, 12):
            self.assertIn(f'href="/uz/sinflar/{n}/"', html)


class GameTests(unittest.TestCase):
    NAMES = {
        "robot": "ROBOT_LEVELS", "types": "TYPE_LEVELS", "trace": "TRACE_LEVELS", "bug": "BUG_LEVELS",
        "turtle": "TURTLE_LEVELS", "parsons": "PARSONS_LEVELS", "memory": "MEMORY_LEVELS",
        "gates": "GATES_LEVELS", "range": "RANGE_LEVELS", "index": "INDEX_LEVELS", "funcs": "FUNCS_LEVELS",
        "crossword": "CROSSWORD_LEVELS", "wordsearch": "WORDSEARCH_LEVELS", "dict": "DICT_LEVELS",
    }

    def test_every_chapter_with_lessons_has_its_own_game(self):
        chapters = {game["chapter"] for game in GAMES}
        for chapter in app.BOOK["chapters"]:
            if chapter["number"]:
                self.assertIn(chapter["id"], chapters)

    def test_game_levels_match_javascript(self):
        source = (JS / "games.js").read_text(encoding="utf-8") + (JS / "games-extra.js").read_text(encoding="utf-8")
        for game in GAMES:
            with self.subTest(game=game["slug"]):
                match = re.search(rf"const {self.NAMES[game['slug']]} = \[(.*?)\n  \];", source, re.S)
                self.assertIsNotNone(match)
                pattern = r"^    \[" if game["slug"] == "types" else r"^    \{"
                self.assertEqual(len(re.findall(pattern, match.group(1), re.M)), game["levels"])

    def test_extra_games_are_registered(self):
        source = (JS / "games-extra.js").read_text(encoding="utf-8")
        for slug in ("parsons", "memory", "gates", "range", "index", "funcs", "crossword", "wordsearch", "dict"):
            self.assertIn(f"GAMES.{slug} = ", source)

    def test_game_translations_complete(self):
        for game in GAMES:
            for field in ("title", "topic", "description"):
                self.assertEqual(set(game[field]), set(LANGUAGES), f"{game['slug']}.{field}")

    def test_book_translations_complete(self):
        book = json.loads((ROOT / "content" / "book.json").read_text(encoding="utf-8"))
        for chapter in book["chapters"]:
            self.assertEqual(set(chapter["title"]), set(LANGUAGES))
            for lesson in chapter["lessons"]:
                self.assertEqual(set(lesson["title"]), set(LANGUAGES))


class CommunityTests(unittest.TestCase):
    def setUp(self):
        import tempfile

        self.tmp = tempfile.TemporaryDirectory()
        # Standart: vaqtinçalik SQLite. .env’dagi haqiqiy DATABASE_URL testlarda HEÇ QAÇON işlatilmaydi.
        # PostgreSQL bilan sinaş uçun alohida sinov bazasi: YD_TEST_DATABASE_URL=postgresql://...
        test_url = os.environ.get("YD_TEST_DATABASE_URL", "")
        app.app.config.update(
            TESTING=True, DATABASE=str(Path(self.tmp.name) / "test.db"), DATABASE_URL=test_url,
            POST_INTERVAL=0, BOT_TOKEN="", ADMIN_CHAT_ID=""
        )
        if test_url:
            with app.app.app_context():
                db = app.community.get_db()
                db.execute("TRUNCATE views, presence, reviews, messages RESTART IDENTITY")
                db.commit()
        self.client = app.app.test_client()
        self.sent = []
        self._original_send = app.community.send_telegram
        app.community.send_telegram = lambda text: self.sent.append(text) or True

    def tearDown(self):
        app.community.send_telegram = self._original_send
        self.tmp.cleanup()

    def test_views_and_online(self):
        key = app.BOOK["lessons"][0]["key"]
        self.assertEqual(self.client.post("/api/views", json={"key": key}).get_json()["views"], 1)
        self.assertEqual(self.client.post("/api/views", json={"key": key}).get_json()["views"], 2)
        self.assertEqual(self.client.post("/api/views", json={"key": "yoq/dars"}).status_code, 404)
        self.client.post("/api/presence", json={"sid": "abcdefgh1"})
        data = self.client.post("/api/presence", json={"sid": "abcdefgh2"}).get_json()
        self.assertEqual(data["online"], 2)
        self.assertEqual(data["total_views"], 2)
        self.assertEqual(self.client.post("/api/presence", json={"sid": "<bad>"}).status_code, 400)
        self.assertEqual(self.client.get(f"/api/stats?lesson={key}").get_json()["views"], 2)

    def test_reviews_are_saved_listed_and_sent_to_telegram(self):
        key = app.BOOK["lessons"][1]["key"]
        response = self.client.post(
            "/api/reviews", json={"target": key, "rating": 5, "kind": "praise", "name": "Ali", "text": "Zōr <b>dars</b>", "lang": "en"}
        )
        self.assertEqual(response.status_code, 201)
        self.client.post("/api/reviews", json={"target": "site", "rating": 3, "kind": "issue", "text": "Kiçik xato bor"})
        self.assertEqual(len(self.sent), 2)
        self.assertIn("Zōr dars", self.sent[0])  # HTML teglar bazaga yozilişdan oldin olib taşlanadi
        self.assertNotIn("<b>dars", self.sent[0])

        lesson_list = self.client.get(f"/api/reviews?target={key}&lang=en").get_json()
        self.assertEqual(lesson_list["count"], 1)
        self.assertEqual(lesson_list["reviews"][0]["target_url"], f"/en/kitob/{key}/")
        everything = self.client.get("/api/reviews?target=all").get_json()
        self.assertEqual(everything["count"], 2)
        self.assertEqual(everything["average"], 4.0)
        self.assertEqual(everything["distribution"]["3"], 1)

    def test_review_validation(self):
        bad = [
            {"target": "site", "rating": 0, "kind": "praise", "text": "salom"},
            {"target": "site", "rating": 6, "kind": "praise", "text": "salom"},
            {"target": "site", "rating": 4, "kind": "yomon", "text": "salom"},
            {"target": "site", "rating": 4, "kind": "praise", "text": "a"},
            {"target": "yoq", "rating": 4, "kind": "praise", "text": "salom"},
        ]
        for body in bad:
            with self.subTest(body=body):
                self.assertEqual(self.client.post("/api/reviews", json=body).status_code, 400)
        # yaşirin maydonni tōldirgan bot — jim e’tiborsiz qoldiriladi
        self.client.post("/api/reviews", json={"target": "site", "rating": 4, "kind": "praise", "text": "spam", "website": "x"})
        self.assertEqual(self.client.get("/api/reviews").get_json()["count"], 0)
        self.assertEqual(self.sent, [])

    def test_throttle(self):
        app.app.config["POST_INTERVAL"] = 60
        app.community._last_post.clear()
        body = {"target": "site", "rating": 4, "kind": "praise", "text": "salom"}
        self.assertEqual(self.client.post("/api/reviews", json=body).status_code, 201)
        self.assertEqual(self.client.post("/api/reviews", json=body).status_code, 429)
        app.community._last_post.clear()

    def test_proxy_ip_trusted_only_from_local_tunnel(self):
        app.app.config["POST_INTERVAL"] = 60
        app.community._last_post.clear()
        body = {"target": "site", "rating": 4, "kind": "praise", "text": "salom"}
        try:
            # Tunnel (cloudflared/ngrok) şu kompyuterdan, 127.0.0.1 dan keladi — haqiqiy IP sarlavhadan olinadi
            tunnel = {"REMOTE_ADDR": "127.0.0.1"}
            first = self.client.post("/api/reviews", json=body, environ_base=tunnel, headers={"CF-Connecting-IP": "203.0.113.7"})
            other = self.client.post("/api/reviews", json=body, environ_base=tunnel, headers={"CF-Connecting-IP": "198.51.100.9"})
            again = self.client.post("/api/reviews", json=body, environ_base=tunnel, headers={"X-Forwarded-For": "203.0.113.7"})
            self.assertEqual((first.status_code, other.status_code, again.status_code), (201, 201, 429))
            # Lokal tarmoqdagi qurilma X-Forwarded-For’ni soxtalaştirsa — e’tiborga olinmaydi
            lan = {"REMOTE_ADDR": "192.168.1.50"}
            self.assertEqual(self.client.post("/api/reviews", json=body, environ_base=lan, headers={"X-Forwarded-For": "1.1.1.1"}).status_code, 201)
            self.assertEqual(self.client.post("/api/reviews", json=body, environ_base=lan, headers={"X-Forwarded-For": "2.2.2.2"}).status_code, 429)
        finally:
            app.app.config["POST_INTERVAL"] = 0
            app.community._last_post.clear()

    def test_proxy_scheme_and_host(self):
        from werkzeug.test import EnvironBuilder
        from werkzeug.wrappers import Request

        seen = {}

        def probe(environ, start_response):
            req = Request(environ)
            seen.update(scheme=req.scheme, host=req.host, ip=req.remote_addr)
            start_response("200 OK", [])
            return [b"ok"]

        wrapped = app.TrustedProxyFix(probe)
        headers = {"X-Forwarded-Proto": "https", "X-Forwarded-Host": "abc.trycloudflare.com", "CF-Connecting-IP": "203.0.113.7"}
        for remote, expected in (
            ("127.0.0.1", {"scheme": "https", "host": "abc.trycloudflare.com", "ip": "203.0.113.7"}),
            ("192.168.1.50", {"scheme": "http", "host": "localhost", "ip": "192.168.1.50"}),  # begona qurilmaga işonilmaydi
        ):
            environ = EnvironBuilder(path="/", headers=headers, environ_base={"REMOTE_ADDR": remote}).get_environ()
            list(wrapped(environ, lambda *args: None))
            self.assertEqual(seen, expected, remote)

    def test_cloud_proxy_mode(self):
        """Render/Railway: TRUST_PROXY=1 — platforma proksisi (127.0.0.1 emas) sarlavhalariga işoniladi."""
        from werkzeug.test import EnvironBuilder
        from werkzeug.wrappers import Request

        seen = {}

        def probe(environ, start_response):
            req = Request(environ)
            seen.update(scheme=req.scheme, host=req.host, ip=req.remote_addr)
            start_response("200 OK", [])
            return [b"ok"]

        cloud = app.TrustedProxyFix(probe, trust_all=True)
        headers = {"X-Forwarded-Proto": "https", "X-Forwarded-Host": "yosh-dasturchi.onrender.com",
                   "X-Forwarded-For": "1.2.3.4, 10.0.0.9", "CF-Connecting-IP": "203.0.113.7"}
        environ = EnvironBuilder(path="/", headers=headers, environ_base={"REMOTE_ADDR": "10.0.0.9"}).get_environ()
        list(cloud(environ, lambda *args: None))
        self.assertEqual(seen, {"scheme": "https", "host": "yosh-dasturchi.onrender.com", "ip": "203.0.113.7"})
        # Standart (TRUST_PROXY yōq): begona manzildan kelgan sarlavhalarga işonilmaydi
        local = app.TrustedProxyFix(probe, trust_all=False)
        environ = EnvironBuilder(path="/", headers=headers, environ_base={"REMOTE_ADDR": "10.0.0.9"}).get_environ()
        list(local(environ, lambda *args: None))
        self.assertEqual(seen["ip"], "10.0.0.9")

    def test_database_backend_and_rows(self):
        import db

        row = db.Row((7, "Ali"), ["id", "name"])
        self.assertEqual((row[0], row["name"], row.keys()), (7, "Ali", ["id", "name"]))
        self.assertEqual(db.PostgresDatabase._sql("SELECT * FROM t WHERE a = ? AND b = ?"), "SELECT * FROM t WHERE a = %s AND b = %s")
        self.assertEqual(db._normalize_url("postgres://u:p@h/d"), "postgresql://u:p@h/d")
        with app.app.app_context():
            backend = app.community.get_db()
            self.assertEqual(backend.kind, "postgres" if os.environ.get("YD_TEST_DATABASE_URL") else "sqlite")
            new_id = backend.insert(
                "INSERT INTO messages (name, contact, topic, text, lang, created_at, sid) VALUES (?, ?, ?, ?, ?, ?, ?)",
                ("Ōqituvçi", "@t", "school", "Salom, qōşiş tekşiruvi", "uz", "2026-01-01T00:00:00+00:00", "abcdefgh1"),
            )
            backend.commit()
            saved = backend.execute("SELECT * FROM messages WHERE id = ?", (new_id,)).fetchone()
            self.assertEqual((saved["name"], saved["text"]), ("Ōqituvçi", "Salom, qōşiş tekşiruvi"))  # yangi alifbo (UTF-8)

    def test_healthz(self):
        response = self.client.get("/healthz")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["ok"])
        self.assertEqual(data["db"], "postgres" if os.environ.get("YD_TEST_DATABASE_URL") else "sqlite")
        self.assertNotIn("postgresql://", response.get_data(as_text=True))  # havola/parol çiqmaydi

    def test_foreign_origin_post_rejected(self):
        body = {"target": "site", "rating": 4, "kind": "praise", "text": "salom"}
        evil = self.client.post("/api/reviews", json=body, headers={"Origin": "https://yomon-sayt.example"})
        self.assertEqual(evil.status_code, 403)
        same = self.client.post("/api/reviews", json=body, headers={"Origin": "http://localhost"})
        self.assertEqual(same.status_code, 201)
        tunnel = self.client.post(
            "/api/reviews", json=body, environ_base={"REMOTE_ADDR": "127.0.0.1"},
            headers={"Origin": "https://abc.trycloudflare.com", "X-Forwarded-Host": "abc.trycloudflare.com", "X-Forwarded-Proto": "https"},
        )
        self.assertEqual(tunnel.status_code, 201)

    def test_contact_message(self):
        body = {"name": "Vali", "contact": "@vali", "topic": "school", "text": "Maktabimizga ulamoqçimiz"}
        self.assertEqual(self.client.post("/api/contact", json=body).status_code, 201)
        self.assertIn("Maktab", self.sent[0])
        self.assertEqual(self.client.post("/api/contact", json={**body, "topic": "x"}).status_code, 400)
        self.assertEqual(self.client.post("/api/contact", json={**body, "contact": ""}).status_code, 400)

    def test_sender_sees_own_contact_messages(self):
        mine, other = "my-browser-123", "other-browser-456"
        body = {"name": "Vali", "contact": "@vali", "topic": "question", "text": "Savolim bor edi"}
        reply = self.client.post("/api/contact", json={**body, "sid": mine})
        self.assertEqual(reply.status_code, 201)
        self.assertEqual(reply.get_json()["message"]["text"], "Savolim bor edi")
        self.assertIn("Savolim bor edi", self.sent[-1])  # botga ham yetib bordi
        self.client.post("/api/contact", json={**body, "text": "Begona xabar matni", "sid": other})

        messages = self.client.get(f"/api/contact/mine?sid={mine}").get_json()["messages"]
        self.assertEqual([m["text"] for m in messages], ["Savolim bor edi"])
        self.assertEqual(self.client.get(f"/api/contact/mine?sid={other}").get_json()["messages"][0]["text"],
                         "Begona xabar matni")
        self.assertEqual(self.client.get("/api/contact/mine?sid=x").status_code, 400)

    def test_pages_have_new_ui(self):
        for lang in LANGUAGES:
            with self.subTest(lang=lang):
                self.assertEqual(self.client.get(f"/{lang}/fikrlar/").status_code, 200)
                html = self.client.get(f"/{lang}/kitob/04-sikllar/for-sikli/").get_data(as_text=True)
                for marker in ("data-look-panel", 'data-font-step="1"', 'type="color"', "data-stat-online",
                               "data-lesson-views", "data-review-form", "data-contact-modal"):
                    self.assertIn(marker, html)

    def test_telegram_is_skipped_without_token(self):
        with app.app.app_context():
            self.assertFalse(self._original_send("salom"))


class ExamTests(unittest.TestCase):
    def setUp(self):
        import tempfile

        import exam

        self.exam = exam
        self.tmp = tempfile.TemporaryDirectory()
        app.app.config.update(
            TESTING=True, DATABASE=str(Path(self.tmp.name) / "exam.db"), DATABASE_URL="",
            POST_INTERVAL=0, BOT_TOKEN="", ADMIN_CHAT_ID="", SITE_URL="https://yd.example",
        )
        self.client = app.app.test_client()
        self.sent = []
        self._original_send = app.community.send_telegram
        app.community.send_telegram = lambda text: self.sent.append(text) or True

    def tearDown(self):
        app.community.send_telegram = self._original_send
        app.app.config["SITE_URL"] = ""
        self.tmp.cleanup()

    def start(self, level="middle", name="Aziza Karimova", lang="uz"):
        response = self.client.post("/api/exam/start", json={"level": level, "name": name, "lang": lang})
        self.assertEqual(response.status_code, 201, response.get_json())
        return response.get_json()

    def stored(self, attempt):
        with app.app.app_context():
            row = app.community.get_db().execute("SELECT * FROM exam_attempts WHERE id = ?", (attempt,)).fetchone()
            return dict(zip(row.keys(), tuple(row)))

    def perfect_answers(self, attempt):
        items = self.exam.bank()["items"]
        answers = []
        for entry in json.loads(self.stored(attempt)["questions"]):
            item = items[entry["id"]]
            if "perm" in entry:
                answers.append(entry["perm"].index(item["answer"]))
            elif item["type"] == "bugline":
                answers.append(item["answer"])
            else:
                answers.append([test["output"] + "\n" for test in item["tests"]])
        return answers

    def test_every_level_has_enough_questions(self):
        pools = self.exam.bank()["pools"]
        for level, info in self.exam.LEVELS.items():
            for kind, count in info["mix"].items():
                with self.subTest(level=level, kind=kind):
                    self.assertGreaterEqual(len(pools[level][kind]), count)
                    if count:
                        self.assertGreater(len(pools[level][kind]), count, "savollar har safar farq qilişi uçun zaxira kerak")

    def test_exam_questions_are_translated(self):
        for item in self.exam.bank()["items"].values():
            texts = [item[key] for key in ("text", "goal", "task", "title") if key in item]
            for value in texts:
                if isinstance(value, dict):
                    with self.subTest(item=item["id"]):
                        self.assertEqual(set(value), set(LANGUAGES))

    def test_python_output_questions_are_correct(self):
        import contextlib
        import io

        for item in self.exam.bank()["items"].values():
            if item["type"] != "output" or item["lang"] != "python":
                continue
            buffer = io.StringIO()
            try:
                with contextlib.redirect_stdout(buffer):
                    exec("\n".join(item["code"]), {})  # noqa: S102 — faqat repozitoriyadagi savollar
                printed = buffer.getvalue().rstrip()
            except Exception:  # noqa: BLE001
                printed = "!error"
            with self.subTest(item=item["id"]):
                self.assertEqual(printed, item["options"][0])
                self.assertEqual(len(set(item["options"])), len(item["options"]))

    def test_bugline_answers_point_to_a_real_line(self):
        for item in self.exam.bank()["items"].values():
            if item["type"] == "bugline":
                for lang in LANGUAGES:
                    lines = self.exam._lines(item["code"], lang)
                    with self.subTest(item=item["id"], lang=lang):
                        self.assertTrue(1 <= item["answer"] <= len(lines))

    def test_pages_open_in_every_language(self):
        for lang in LANGUAGES:
            for route in ("/imtihon/", "/imtihon/beginner/", "/imtihon/middle/", "/imtihon/advanced/"):
                with self.subTest(lang=lang, route=route):
                    self.assertEqual(self.client.get(f"/{lang}{route}").status_code, 200)
        self.assertEqual(self.client.get("/uz/imtihon/expert/").status_code, 404)
        self.assertIn('href="/uz/imtihon/"', self.client.get("/uz/").get_data(as_text=True))

    def test_answers_are_never_sent_to_the_browser(self):
        data = self.start("advanced")
        self.assertEqual(len(data["questions"]), self.exam.question_count("advanced"))
        text = json.dumps(data, ensure_ascii=False)
        self.assertNotIn('"answer"', text)
        self.assertNotIn('"tests"', text)
        allowed = {
            "choice": {"type", "points", "text", "options"},
            "output": {"type", "points", "text", "code", "code_lang", "options", "mono"},
            "bugline": {"type", "points", "text", "goal", "lines", "code_lang"},
            "code": {"type", "points", "title", "task", "starter", "inputs"},  # kutilgan natijalar yōq
        }
        for question in data["questions"]:
            self.assertEqual(set(question), allowed[question["type"]])

    def test_perfect_attempt_gets_a_verifiable_certificate(self):
        data = self.start("middle", name="  Aziza   Karimova ")
        answers = self.perfect_answers(data["attempt"])
        result = self.client.post(f"/api/exam/{data['attempt']}/submit", json={"answers": answers, "lang": "ru"}).get_json()
        self.assertTrue(result["passed"])
        self.assertEqual(result["percent"], 100)
        self.assertEqual(result["topics"], [])
        cert = result["certificate"]
        self.assertRegex(cert["id"], r"^YD-O-[2-9A-HJ-NP-Z]{8}$")
        self.assertEqual(cert["name"], "Aziza Karimova")
        self.assertEqual(cert["verify"], f"https://yd.example/sertifikat/{cert['id']}")
        self.assertTrue(any(cert["id"] in text for text in self.sent))

        # Bir uriniş faqat bir marta qabul qilinadi
        again = self.client.post(f"/api/exam/{data['attempt']}/submit", json={"answers": answers})
        self.assertEqual(again.status_code, 410)

        page = self.client.get(f"/ru/sertifikat/{cert['id']}/")
        self.assertEqual(page.status_code, 200)
        html = page.get_data(as_text=True)
        self.assertIn("Aziza Karimova", html)
        self.assertIn("Подлинный сертификат", html)
        self.assertEqual(self.client.get(f"/uz/sertifikat/{cert['id'].lower()}/").status_code, 302)
        short = self.client.get(f"/sertifikat/{cert['id']}")
        self.assertEqual(short.status_code, 302)
        self.assertTrue(short.headers["Location"].endswith(f"/sertifikat/{cert['id']}/"))
        lookup = self.client.get(f"/en/sertifikat/?id={cert['id'].lower()}")
        self.assertTrue(lookup.headers["Location"].endswith(f"/en/sertifikat/{cert['id']}/"))

        svg = self.client.get(f"/sertifikat/{cert['id']}/rasm.svg?lang=en")
        self.assertEqual(svg.mimetype, "image/svg+xml")
        body = svg.get_data(as_text=True)
        self.assertIn("CERTIFICATE", body)
        self.assertIn("Aziza Karimova", body)
        self.assertIn(f"yd.example/sertifikat/{cert['id']}", body)
        self.assertIn("<path d=\"M", body)  # QR-kod

    def test_failed_attempt_lists_topics_to_review(self):
        data = self.start("beginner", lang="en")
        result = self.client.post(f"/api/exam/{data['attempt']}/submit", json={"answers": [], "lang": "en"}).get_json()
        self.assertFalse(result["passed"])
        self.assertEqual(result["percent"], 0)
        self.assertNotIn("certificate", result)
        self.assertTrue(result["topics"])
        for topic in result["topics"]:
            self.assertTrue(topic["url"].startswith("/en/"))
            self.assertEqual(self.client.get(topic["url"].split("#")[0]).status_code, 200)

    def test_code_task_needs_every_test_for_full_points(self):
        item = next(item for item in self.exam.bank()["items"].values() if item["type"] == "code")
        entry = {"id": item["id"]}
        outputs = [test["output"] for test in item["tests"]]
        self.assertEqual(self.exam.score_question(entry, outputs), 2)
        self.assertEqual(self.exam.score_question(entry, [o + "  \n\n" for o in outputs]), 2)
        self.assertEqual(self.exam.score_question(entry, outputs[:-1] + ["?"]), 1)
        self.assertEqual(self.exam.score_question(entry, ["?"] * len(outputs)), 0)
        self.assertEqual(self.exam.score_question(entry, None), 0)

    def test_expired_attempt_is_rejected(self):
        data = self.start("beginner")
        with app.app.app_context():
            db = app.community.get_db()
            db.execute("UPDATE exam_attempts SET deadline = 0 WHERE id = ?", (data["attempt"],))
            db.commit()
        self.assertEqual(self.client.get(f"/api/exam/{data['attempt']}").status_code, 410)
        response = self.client.post(f"/api/exam/{data['attempt']}/submit", json={"answers": self.perfect_answers(data["attempt"])})
        self.assertEqual(response.status_code, 410)
        self.assertEqual(response.get_json()["error"], "expired")

    def test_resume_returns_the_same_questions(self):
        data = self.start("middle")
        again = self.client.get(f"/api/exam/{data['attempt']}?lang=uz").get_json()
        self.assertEqual(again["questions"], data["questions"])

    def test_leaving_or_screenshot_stops_the_exam(self):
        data = self.start("middle")
        answers = self.perfect_answers(data["attempt"])
        response = self.client.post(f"/api/exam/{data['attempt']}/abort", json={"reason": "screenshot"})
        self.assertEqual(response.get_json(), {"ok": True, "aborted": True, "reason": "screenshot"})
        self.assertEqual(self.stored(data["attempt"])["ended_reason"], "screenshot")
        # Tōxtatilgan urinişni davom ettirib ham, yuborib ham bōlmaydi — sertifikat berilmaydi
        resume = self.client.get(f"/api/exam/{data['attempt']}")
        self.assertEqual(resume.status_code, 410)
        self.assertEqual(resume.get_json()["reason"], "screenshot")
        submit = self.client.post(f"/api/exam/{data['attempt']}/submit", json={"answers": answers})
        self.assertEqual(submit.status_code, 410)
        with app.app.app_context():
            count = app.community.get_db().execute("SELECT COUNT(*) FROM certificates").fetchone()[0]
        self.assertEqual(count, 0)
        # Takroriy va nomaʼlum sabab
        again = self.client.post(f"/api/exam/{data['attempt']}/abort", json={"reason": "hack"}).get_json()
        self.assertFalse(again["aborted"])
        self.assertEqual(self.client.post("/api/exam/x/abort", json={}).status_code, 404)

    def test_finished_attempt_cannot_be_aborted_afterwards(self):
        data = self.start("beginner")
        self.client.post(f"/api/exam/{data['attempt']}/submit", json={"answers": []})
        result = self.client.post(f"/api/exam/{data['attempt']}/abort", json={"reason": "hidden"}).get_json()
        self.assertFalse(result["aborted"])
        self.assertEqual(self.stored(data["attempt"])["ended_reason"], "")

    def test_old_database_gets_the_new_column(self):
        import sqlite3

        import db as database

        path = Path(self.tmp.name) / "old.db"
        conn = sqlite3.connect(path)
        conn.execute("CREATE TABLE exam_attempts (id TEXT PRIMARY KEY, level TEXT NOT NULL, lang TEXT NOT NULL, name TEXT NOT NULL, "
                     "questions TEXT NOT NULL, started_at REAL NOT NULL, deadline REAL NOT NULL, finished INTEGER NOT NULL DEFAULT 0)")
        conn.commit()
        conn.close()
        backend = database.SQLiteDatabase(path)
        columns = {row[1] for row in backend.execute("PRAGMA table_info(exam_attempts)")}
        backend.close()
        self.assertIn("ended_reason", columns)

    def test_exam_page_warns_about_the_strict_rules(self):
        html = self.client.get("/uz/imtihon/middle/").get_data(as_text=True)
        self.assertIn("exam-strict", html)
        self.assertIn("data-exam-confirm", html)
        self.assertIn("exam_aborted_screenshot", html)
        self.assertIn("data-exam-toast", html)
        self.assertIn("exam_copy_blocked", html)

    def test_bad_input_is_rejected(self):
        self.assertEqual(self.client.post("/api/exam/start", json={"level": "middle", "name": " 1 "}).status_code, 400)
        self.assertEqual(self.client.post("/api/exam/start", json={"level": "pro", "name": "Aziza"}).status_code, 404)
        self.assertEqual(self.client.post("/api/exam/nope/submit", json={"answers": []}).status_code, 404)
        self.assertEqual(self.client.get("/uz/sertifikat/YD-O-AAAAAAAA/").status_code, 404)
        self.assertEqual(self.client.get("/sertifikat/YD-O-AAAAAAAA/rasm.svg").status_code, 404)

    def test_share_preview_tags(self):
        html = self.client.get("/ru/kitob/").get_data(as_text=True)
        self.assertIn('<meta property="og:image" content="https://yd.example/static/og/og-ru.png">', html)
        self.assertIn('<meta name="twitter:card" content="summary_large_image">', html)
        for lang in LANGUAGES:
            self.assertTrue((ROOT / "static" / "og" / f"og-{lang}.png").is_file())
        for variant in "abc":
            self.assertTrue((ROOT / "static" / "brand" / f"logo-{variant}.svg").is_file())


class RenderTests(unittest.TestCase):
    def test_tabs_runner_and_scratch(self):
        html, _ = render_markdown(":::tabs\n```python-run\nprint(1)\n```\n```scratch\nevent: start\n  motion: yur\n```\n:::\n")
        self.assertIn('class="code-tabs"', html)
        self.assertIn("data-runner", html)
        self.assertIn('class="sb sb-event"', html)
        self.assertIn('style="--depth:1"', html)

    def test_cpp_runner(self):
        full = "```cpp\n#include <iostream>\nint main() { int a; std::cin >> a; std::cout << a; }\n```\n"
        html, _ = render_markdown(full)
        self.assertIn("data-cpp-runner", html)
        self.assertIn("data-stdin", html)  # cin bor — kiritiş maydoni çiqadi
        self.assertIn("Işga tuşiriş", html)
        no_input, _ = render_markdown("```cpp\nint main() { return 0; }\n```\n")
        self.assertIn("data-cpp-runner", no_input)
        self.assertNotIn("data-stdin", no_input)
        snippet, _ = render_markdown("```cpp\nint x = 5;\n```\n")  # main() yōq — oddiy kod
        self.assertNotIn("data-cpp-runner", snippet)
        self.assertIn('class="language-cpp"', snippet)
        # Python runner ōzgarmagan: data-runner (C++ dan alohida atribut)
        py, _ = render_markdown("```python-run\nprint(1)\n```\n")
        self.assertIn("data-runner>", py)
        self.assertNotIn("data-cpp-runner", py)

    def test_mobile_and_pwa(self):
        client = app.app.test_client()
        html = client.get("/uz/kitob/03-shartlar/taqqoslash/").get_data(as_text=True)
        self.assertIn('content="width=device-width, initial-scale=1.0, viewport-fit=cover"', html)
        self.assertIn('rel="manifest" href="/manifest.json"', html)
        self.assertIn("apple-touch-icon", html)
        self.assertIn('class="bottom-nav"', html)  # telefonda pastki navigatsiya
        self.assertIn("data-toc-toggle", html)  # “Uşbu sahifada” tugmasi
        self.assertIn('id="page-toc"', html)
        self.assertIn("data-search-toggle", html)
        self.assertIn("data-actions-toggle", html)
        self.assertIn("css/mobile.css", html)
        manifest = client.get("/manifest.json")
        self.assertEqual(manifest.status_code, 200)
        self.assertEqual(manifest.mimetype, "application/manifest+json")
        data = json.loads(manifest.get_data(as_text=True))
        self.assertEqual(data["short_name"], "Yoş dasturçi")
        self.assertEqual(data["display"], "standalone")
        self.assertTrue({"192x192", "512x512"} <= {icon["sizes"] for icon in data["icons"]})
        self.assertTrue(any(icon.get("purpose") == "maskable" for icon in data["icons"]))
        for icon in data["icons"]:
            self.assertEqual(client.get(icon["src"]).status_code, 200, icon["src"])
        worker = client.get("/service-worker.js")
        self.assertEqual(worker.status_code, 200)
        self.assertIn("javascript", worker.mimetype)
        self.assertEqual(worker.headers.get("Cache-Control"), "no-cache")
        self.assertEqual(client.get("/static/offline.html").status_code, 200)
        self.assertEqual(client.get("/favicon.ico").status_code, 200)

    def test_quiz_question_is_one_text_block(self):
        html, _ = render_markdown(":::quiz\n? `print(1)` nima qiladi?\n- a\n+ b\n:::\n")
        self.assertIn('<span class="quiz-q-text"><code>print(1)</code> nima qiladi?</span>', html)

    def test_js_runner(self):
        html, _ = render_markdown('```javascript\nconst x = Number(prompt("Son?"));\nconsole.log(x * 2);\n```\n')
        self.assertIn("data-js-runner", html)
        self.assertIn("data-stdin", html)  # prompt bor — kiritiş maydoni çiqadi
        self.assertIn("Kiritiş (prompt uçun)", html)
        plain, _ = render_markdown("```js\nconsole.log(1);\n```\n")
        self.assertIn("data-js-runner", plain)
        self.assertNotIn("data-stdin", plain)
        dom, _ = render_markdown('```javascript\ntugma.addEventListener("click", f);\ndocument.title = "x";\n```\n')
        self.assertNotIn("data-js-runner", dom)  # sahifa elementlariga tayanadigan parça
        data, _ = render_markdown('```javascript\n{"ism": "Aziza", "sinf": 9}\n```\n')
        self.assertNotIn("data-js-runner", data)  # JSON namunasi — dastur emas
        tabs, _ = render_markdown(":::tabs\n```python-run\nprint(1)\n```\n```javascript\nconsole.log(1);\n```\n:::\n")
        self.assertIn("data-runner>", tabs)
        self.assertIn("data-js-runner", tabs)

    def test_scratch_runner(self):
        html, _ = render_markdown("```scratch\nevent: ▶ bosilganda\n  looks: `Salom` de\n```\n")
        self.assertIn("data-scratch-run", html)
        self.assertIn("data-stage-wrap", html)
        self.assertIn('data-src="`Salom` de"', html)
        self.assertIn('data-depth="1"', html)
        ru, _ = render_markdown("```scratch\nevent: ▶ нажат\n```\n", lang="ru")
        self.assertIn("Запустить", ru)

    def test_runner_script_on_pages(self):
        for path in ("/uz/kitob/02-ozgaruvchilar/kiritish-va-amallar/", "/uz/sinflar/3/"):
            html = app.app.test_client().get(path).get_data(as_text=True)
            self.assertIn("js/code-runner.js", html)

    def test_render_language(self):
        html, _ = render_markdown("```python-run\nprint(1)\n```\n:::quiz\n? Q\n- a\n+ b\n:::\n", lang="ru")
        self.assertIn("Запустить", html)
        self.assertIn("Проверьте себя", html)

    def test_quiz(self):
        html, _ = render_markdown(":::quiz\n? Savol `x`\n- a\n+ b\n> izoh\n:::\n")
        self.assertIn('data-answer="1"', html)
        self.assertIn("<code>x</code>", html)

    def test_code_is_escaped(self):
        html, _ = render_markdown("```python-run\nprint('<script>')\n```\n")
        self.assertNotIn("<script>", html)

    def test_headings_numbered_once(self):
        html, toc = render_markdown("## Bir\n### Içki\n## Ikki\n", number="3.2")
        self.assertEqual(html.count('class="anchor"'), 3)
        self.assertEqual([item["number"] for item in toc], ["3.2.1", "3.2.2"])

    def test_mermaid(self):
        html, _ = render_markdown('```mermaid\nflowchart TD\n    A["x < y"] --> B\n```\n')
        self.assertIn('<pre class="mermaid">', html)
        self.assertIn("x &lt; y", html)  # ekranlangan, Mermaid textContent ōqiydi
        self.assertNotIn("```", html)

    def test_plain_text(self):
        self.assertEqual(plain_text("## Sarlavha\n::: widget x\n**qalin** `kod`"), "Sarlavha qalin kod")


class RunnerTests(unittest.TestCase):
    """Brauzerda kod bajariş (code-runner.js): CSP va Scratch matnini birlaştiriş."""

    def test_js_sandbox_scripts_carry_the_page_nonce(self):
        # srcdoc iframe CSP’ni meros oladi: nonce’siz skript bloklanadi va JavaScript misollari jim qoladi
        source = (Path(app.ROOT) / "static/js/code-runner.js").read_text(encoding="utf-8")
        self.assertIn('<script nonce="${PAGE_NONCE}">', source)
        self.assertNotIn("<script>", source)

    def test_lesson_with_js_example_has_a_nonce_for_the_sandbox(self):
        with app.app.test_client() as client:
            saved = app.app.config["LOGIN_REQUIRED"]
            app.app.config["LOGIN_REQUIRED"] = False
            try:
                response = client.get("/uz/kitob/04-sikllar/for-sikli/")
            finally:
                app.app.config["LOGIN_REQUIRED"] = saved
        html = response.get_data(as_text=True)
        nonce = re.search(r"'nonce-([^']+)'", response.headers["Content-Security-Policy"]).group(1)
        self.assertIn("data-js-runner", html)
        self.assertIn(f'<script nonce="{nonce}"', html)

    def test_uz_scratch_text_is_joined_with_the_join_block(self):
        for path in (Path(app.ROOT) / "content/uz").rglob("*.md"):
            for block in re.findall(r"```scratch\n(.*?)```", path.read_text(encoding="utf-8"), re.S):
                for text in block.splitlines():
                    if re.search(r"^\s*looks:.*` va ", text):
                        self.assertIn("ni birlaştir", text, path)


if __name__ == "__main__":
    unittest.main()
