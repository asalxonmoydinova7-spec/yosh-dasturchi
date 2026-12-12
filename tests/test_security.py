"""Kiriş (Telegram, Google) va sayt xavfsizligi: CSRF, limit, sanitizatsiya, sarlavhalar."""

import hashlib
import hmac
import json
import re
import sys
import tempfile
import time
import unittest
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from flask.testing import FlaskClient  # noqa: E402

import app  # noqa: E402
import auth  # noqa: E402
import security  # noqa: E402

TOKEN = "123456789:TEST-token-for-unit-tests"


def widget_payload(token=TOKEN, **overrides):
    data = {"id": 4242, "first_name": "Ali", "last_name": "Valiyev", "username": "ali",
            "photo_url": "https://t.me/i/userpic/320/ali.jpg", "auth_date": int(time.time())}
    data.update(overrides)
    check = "\n".join(f"{key}={data[key]}" for key in sorted(data))
    secret = hashlib.sha256(token.encode()).digest()
    data["hash"] = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    return data


def webapp_init_data(token=TOKEN, auth_date=None):
    values = {
        "query_id": "AAH",
        "user": json.dumps({"id": 777, "first_name": "Malika", "photo_url": "https://t.me/i/userpic/m.jpg"}),
        "auth_date": str(auth_date or int(time.time())),
    }
    check = "\n".join(f"{key}={values[key]}" for key in sorted(values))
    secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    values["hash"] = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    return urllib.parse.urlencode(values)


def fake_id_token(claims):
    import base64

    def part(obj):
        return base64.urlsafe_b64encode(json.dumps(obj).encode()).rstrip(b"=").decode()

    return f"{part({'alg': 'RS256'})}.{part(claims)}.c2ln"


class SecurityTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.saved = dict(app.app.config)
        app.app.config.update(
            TESTING=True, DATABASE=str(Path(self.tmp.name) / "sec.db"), DATABASE_URL="",
            POST_INTERVAL=0, BOT_TOKEN=TOKEN, ADMIN_CHAT_ID="", TELEGRAM_BOT_USERNAME="test_bot",
            GOOGLE_CLIENT_ID="client-123.apps.googleusercontent.com", GOOGLE_CLIENT_SECRET="secret",
            SITE_URL="", CSRF_ENABLED=True, RATELIMIT_ENABLED=False, LOGIN_REQUIRED=False,
        )
        security.limiter.reset()
        # Oddiy klient: CSRF token avtomatik qōşilmaydi (test_app.py’dagi CsrfClient’dan farqli)
        self.client = FlaskClient(app.app, app.app.response_class, use_cookies=True)

    def tearDown(self):
        app.app.config.clear()
        app.app.config.update(self.saved)
        security.limiter.reset()
        self.tmp.cleanup()

    def token(self):
        cookie = self.client.get_cookie("yd-csrf")
        if cookie is None:
            self.client.get("/uz/")
            cookie = self.client.get_cookie("yd-csrf")
        return cookie.value

    def post(self, url, body=None):
        return self.client.post(url, json=body or {}, headers={"X-CSRF-Token": self.token()})


class HeaderTests(SecurityTestCase):
    def test_security_headers_and_nonce(self):
        response = self.client.get("/uz/")
        headers = response.headers
        self.assertEqual(headers["X-Frame-Options"], "DENY")
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
        csp = headers["Content-Security-Policy"]
        self.assertIn("frame-ancestors 'none'", csp)
        self.assertIn("object-src 'none'", csp)
        self.assertNotIn("'unsafe-inline'", csp.split("script-src")[1].split(";")[0])
        nonce = re.search(r"'nonce-([^']+)'", csp).group(1)
        html = response.get_data(as_text=True)
        inline = re.findall(r"<script(?![^>]*\bsrc=)[^>]*>", html)
        self.assertTrue(inline)
        for tag in inline:
            self.assertIn(f'nonce="{nonce}"', tag)
        # Har bir sōrovda yangi nonce
        self.assertNotEqual(nonce, re.search(r"'nonce-([^']+)'", self.client.get("/uz/").headers["Content-Security-Policy"]).group(1))

    def test_every_inline_script_in_templates_has_a_nonce(self):
        for path in (Path(app.ROOT) / "templates").rglob("*.html"):
            for tag in re.findall(r"<script(?![^>]*\bsrc=)[^>]*>", path.read_text(encoding="utf-8")):
                self.assertIn("csp_nonce()", tag, path)

    def test_session_cookie_is_httponly_and_lax(self):
        response = self.client.get("/uz/")
        cookies = response.headers.getlist("Set-Cookie")
        session_cookie = next(item for item in cookies if item.startswith("yd-session="))
        self.assertIn("HttpOnly", session_cookie)
        self.assertIn("SameSite=Lax", session_cookie)
        csrf_cookie = next(item for item in cookies if item.startswith("yd-csrf="))
        self.assertNotIn("HttpOnly", csrf_cookie)


class PrivacyPageTests(SecurityTestCase):
    def test_privacy_page_in_every_language(self):
        headings = {"uz": "Maxfiylik siyosati", "ru": "Политика конфиденциальности", "en": "Privacy Policy"}
        for lang, heading in headings.items():
            with self.subTest(lang=lang):
                response = self.client.get(f"/{lang}/maxfiylik/")
                self.assertEqual(response.status_code, 200)
                self.assertIn(f"<h1>{heading}</h1>", response.get_data(as_text=True))
        self.assertIn('href="/uz/maxfiylik/"', self.client.get("/uz/").get_data(as_text=True))


class LoginGateTests(SecurityTestCase):
    def setUp(self):
        super().setUp()
        app.app.config["LOGIN_REQUIRED"] = True

    def test_guest_sees_only_the_login_page(self):
        for path in ("/uz/", "/ru/kitob/", "/en/imtihon/", "/uz/qidiruv.json"):
            with self.subTest(path=path):
                response = self.client.get(path)
                if path.endswith(".json"):
                    self.assertEqual(response.status_code, 401)
                    continue
                html = response.get_data(as_text=True)
                self.assertIn("data-auth-gate", html)
                self.assertNotIn('class="top-nav"', html)
                self.assertEqual(response.headers["Cache-Control"], "no-store")
        self.assertEqual(self.post("/api/reviews", {"target": "site", "rating": 5, "kind": "praise", "text": "salom"}).status_code, 401)
        self.assertEqual(self.client.get("/api/stats").status_code, 401)

    def test_public_pages_stay_open(self):
        for path in ("/healthz", "/uz/maxfiylik/", "/manifest.json", "/auth/me", "/static/js/auth.js"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                if not path.startswith("/static/"):
                    self.assertNotIn(b"data-auth-gate", response.get_data())

    def test_site_opens_after_login(self):
        self.post("/auth/telegram", {"telegram": widget_payload()})
        html = self.client.get("/uz/").get_data(as_text=True)
        self.assertNotIn("data-auth-gate", html)
        self.assertIn('class="top-nav"', html)
        self.post("/auth/logout")
        self.assertIn("data-auth-gate", self.client.get("/uz/").get_data(as_text=True))

    def test_login_is_asked_again_on_a_new_visit_and_progress_stays(self):
        app.app.config["LOGIN_IDLE_MINUTES"] = 30
        self.post("/auth/telegram", {"telegram": widget_payload(id=777)})
        self.assertEqual(self.post("/api/progress", {"data": {"stars": {"robot": [3]}}}).status_code, 200)
        cookie = self.client.get_cookie("yd-session")
        self.assertIsNone(cookie.expires)  # brauzer yopilganda kiriş tugaydi
        with self.client.session_transaction() as sess:
            sess["seen"] = int(time.time()) - 31 * 60  # 31 daqiqa heç narsa oçilmadi
        self.assertIn("data-auth-gate", self.client.get("/uz/").get_data(as_text=True))
        self.post("/auth/telegram", {"telegram": widget_payload(id=777)})
        self.assertNotIn("data-auth-gate", self.client.get("/uz/").get_data(as_text=True))
        self.assertEqual(self.client.get("/api/progress").get_json()["data"]["stars"]["robot"][0], 3)

    def test_finished_game_links_to_next_topic_and_game(self):
        self.post("/auth/telegram", {"telegram": widget_payload()})
        html = self.client.get("/ru/oyinlar/parsons/").get_data(as_text=True)
        self.assertIn('data-hub-url="/ru/oyinlar/"', html)
        self.assertRegex(html, r'data-next-topic-url="/ru/kitob/[^"]+/"')
        self.assertIn('data-next-game-url="/ru/oyinlar/types/"', html)

    def test_gate_is_off_when_no_login_method_works(self):
        app.app.config.update(BOT_TOKEN="", GOOGLE_CLIENT_ID="")
        self.assertNotIn("data-auth-gate", self.client.get("/uz/").get_data(as_text=True))


class ProgressTests(SecurityTestCase):
    def login(self, user_id=4242):
        self.post("/auth/telegram", {"telegram": widget_payload(id=user_id)})

    def test_requires_login(self):
        self.assertEqual(self.client.get("/api/progress").status_code, 401)
        self.assertEqual(self.post("/api/progress", {"data": {}}).status_code, 401)

    def test_saved_and_restored_on_another_device(self):
        self.login()
        lesson = app.BOOK["lessons"][3]["key"]
        data = {
            "done": [lesson, lesson, "yoq/dars", 5],
            "stars": {"robot": [3, 2, 9, "x"], "yoq-oyin": [3]},
            "settings": {"theme": "dark", "code_lang": "python", "look": {"zoom": 1.2, "bg": "#000000", "accent": "red"}},
            "last": {"path": "/uz/kitob/04-sikllar/for-sikli/", "title": "<b>for</b> sikli", "scroll": 0.4, "at": 1765000000},
            "boşqa": "kerak emas",
        }
        self.assertEqual(self.post("/api/progress", {"data": data}).status_code, 200)
        # Boşqa qurilma: yangi brauzer, xuddi şu akkaunt
        other = FlaskClient(app.app, app.app.response_class, use_cookies=True)
        other.get("/uz/")
        other.post("/auth/telegram", json={"telegram": widget_payload()},
                   headers={"X-CSRF-Token": other.get_cookie("yd-csrf").value})
        saved = other.get("/api/progress").get_json()
        self.assertGreater(saved["updated_at"], 0)
        self.assertEqual(saved["data"], {
            "done": [lesson],
            "stars": {"robot": [3, 2, 0, 0]},  # 9 va "x" — notōḡri, 0 bōladi
            "settings": {"theme": "dark", "code_lang": "python", "look": {"zoom": 1.2, "bg": "#000000"}},
            "last": {"path": "/uz/kitob/04-sikllar/for-sikli/", "title": "for sikli", "scroll": 0.4, "at": 1765000000},
        })

    def test_users_do_not_see_each_other(self):
        self.login(1)
        self.post("/api/progress", {"data": {"done": [app.BOOK["lessons"][0]["key"]]}})
        self.post("/auth/logout")
        self.login(2)
        self.assertEqual(self.client.get("/api/progress").get_json()["data"]["done"], [])

    def test_unsafe_last_path_is_dropped(self):
        self.login()
        for path in ("//evil.com", "https://evil.com/", "/api/progress", "javascript:alert(1)"):
            self.post("/api/progress", {"data": {"last": {"path": path, "title": "x", "at": 1}}})
            self.assertIsNone(self.client.get("/api/progress").get_json()["data"]["last"], path)


class SeoTests(SecurityTestCase):
    GOOGLEBOT = "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"

    def setUp(self):
        super().setUp()
        import seo
        self.seo = seo
        seo.clear_cache()
        app.app.config["LOGIN_REQUIRED"] = True
        self.original = (seo.socket.gethostbyaddr, seo.socket.getaddrinfo)
        self.host = "crawl-66-249-66-1.googlebot.com"
        seo.socket.gethostbyaddr = lambda ip: (self.host, [], [ip])
        seo.socket.getaddrinfo = lambda host, port: [(2, 1, 6, "", ("127.0.0.1", 0))]

    def tearDown(self):
        self.seo.socket.gethostbyaddr, self.seo.socket.getaddrinfo = self.original
        self.seo.clear_cache()
        super().tearDown()

    def test_verified_googlebot_sees_content_with_paywall_markup(self):
        html = self.client.get("/uz/kitob/", headers={"User-Agent": self.GOOGLEBOT}).get_data(as_text=True)
        self.assertNotIn("data-auth-gate", html)
        self.assertIn('class="top-nav"', html)
        data = json.loads(re.search(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.S).group(1))
        self.assertIs(data["isAccessibleForFree"], False)
        self.assertEqual(data["hasPart"]["cssSelector"], "#main")

    def test_fake_googlebot_gets_login_page(self):
        self.host = "evil.example.com"  # teskari DNS Google’ga tegişli emas
        html = self.client.get("/uz/kitob/", headers={"User-Agent": self.GOOGLEBOT}).get_data(as_text=True)
        self.assertIn("data-auth-gate", html)
        self.seo.clear_cache()
        self.host = "crawl.googlebot.com.evil.net"
        self.assertIn("data-auth-gate", self.client.get("/uz/", headers={"User-Agent": self.GOOGLEBOT}).get_data(as_text=True))

    def test_normal_visitors_never_trigger_dns(self):
        def boom(ip):
            raise AssertionError("DNS sōrovi kerak emas")
        self.seo.socket.gethostbyaddr = boom
        self.assertIn("data-auth-gate", self.client.get("/uz/").get_data(as_text=True))

    def test_robots_and_sitemap(self):
        robots = self.client.get("/robots.txt").get_data(as_text=True)
        self.assertIn("Disallow: /api/", robots)
        self.assertIn("Sitemap: http://localhost/sitemap.xml", robots)
        sitemap = self.client.get("/sitemap.xml")
        self.assertEqual(sitemap.status_code, 200)
        xml = sitemap.get_data(as_text=True)
        lesson = app.BOOK["lessons"][3]
        for lang in ("uz", "ru", "en"):
            self.assertIn(f"<loc>http://localhost/{lang}/kitob/{lesson['chapter_id']}/{lesson['slug']}/</loc>", xml)
        self.assertIn('hreflang="ru"', xml)


class CsrfTests(SecurityTestCase):
    def test_post_without_token_is_rejected(self):
        self.client.get("/uz/")
        body = {"target": "site", "rating": 5, "kind": "praise", "text": "Juda yaxşi"}
        self.assertEqual(self.client.post("/api/reviews", json=body).status_code, 403)
        self.assertEqual(self.client.post("/api/reviews", json=body, headers={"X-CSRF-Token": "soxta"}).status_code, 403)
        self.assertEqual(self.client.post("/auth/logout").status_code, 403)
        self.assertEqual(self.post("/api/reviews", body).status_code, 201)

    def test_token_from_another_session_is_rejected(self):
        other = FlaskClient(app.app, app.app.response_class, use_cookies=True)
        other.get("/uz/")
        stolen = other.get_cookie("yd-csrf").value
        self.client.get("/uz/")
        response = self.client.post("/api/contact", json={}, headers={"X-CSRF-Token": stolen})
        self.assertEqual(response.status_code, 403)


class RateLimitTests(SecurityTestCase):
    def test_comments_are_limited_per_ip(self):
        app.app.config.update(RATELIMIT_ENABLED=True, RATE_LIMIT_COMMENTS=3)
        body = {"target": "site", "rating": 4, "kind": "praise", "text": "Yaxşi dars"}
        codes = [self.post("/api/reviews", body).status_code for _ in range(4)]
        self.assertEqual(codes, [201, 201, 201, 429])
        response = self.post("/api/reviews", body)
        self.assertIn("Retry-After", response.headers)
        self.assertEqual(response.get_json()["error"], "too_many")

    def test_auth_is_limited(self):
        app.app.config.update(RATELIMIT_ENABLED=True, RATE_LIMIT_AUTH=2)
        codes = [self.post("/auth/telegram", {"telegram": {"id": "1", "hash": "x"}}).status_code for _ in range(3)]
        self.assertEqual(codes, [403, 403, 429])

    def test_exam_submit_is_limited(self):
        app.app.config.update(RATELIMIT_ENABLED=True, RATE_LIMIT_EXAM=1)
        attempt = "A" * 24
        self.assertEqual(self.post(f"/api/exam/{attempt}/submit", {"answers": []}).status_code, 404)
        self.assertEqual(self.post(f"/api/exam/{attempt}/submit", {"answers": []}).status_code, 429)


class SanitizeTests(unittest.TestCase):
    def test_tags_are_removed_but_code_survives(self):
        clean = security.clean_text
        self.assertEqual(clean("<script>alert(1)</script>Salom", 100), "Salom")
        self.assertEqual(clean('<img src=x onerror="alert(1)">rasm', 100), "rasm")
        self.assertEqual(clean("<x-evil onclick=alert(1)>a</x-evil>", 100), "a")
        self.assertEqual(clean("<zz onmouseover=alert(1)>b", 100), "b")
        self.assertEqual(clean("<scr<script>ipt>alert(1)", 100), "alert(1)")
        self.assertEqual(clean("<b>Zōr</b> dars", 100), "Zōr dars")
        self.assertEqual(clean("vector<int> v; if x<y and y>z:", 100), "vector<int> v; if x<y and y>z:")
        self.assertEqual(clean("Ali\x00‮  Valiyev\n", 100, multiline=False), "Ali Valiyev")

    def test_stored_review_has_no_html(self):
        case = SecurityTestCase("run")
        case.setUp()
        try:
            body = {"target": "site", "rating": 5, "kind": "praise", "name": "<b>Ali</b>",
                    "text": "Zōr <img src=x onerror=alert(1)>dars"}
            review = case.post("/api/reviews", body).get_json()["review"]
            self.assertEqual(review["name"], "Ali")
            self.assertEqual(review["text"], "Zōr dars")
        finally:
            case.tearDown()


class TelegramAuthTests(SecurityTestCase):
    def test_widget_login_and_logout(self):
        self.assertIsNone(self.client.get("/auth/me").get_json()["user"])
        response = self.post("/auth/telegram", {"telegram": widget_payload()})
        self.assertEqual(response.status_code, 200, response.get_data(as_text=True))
        me = self.client.get("/auth/me").get_json()
        self.assertEqual(me["user"]["name"], "Ali Valiyev")
        self.assertEqual(me["user"]["provider"], "telegram")
        self.assertEqual(me["user"]["avatar"], "https://t.me/i/userpic/320/ali.jpg")
        self.assertTrue(me["providers"]["telegram"])
        self.assertEqual(me["telegram_bot_id"], 123456789)
        # Kirişdan keyin CSRF token yangilanadi — eski token endi yaroqsiz
        self.assertEqual(self.post("/auth/logout").status_code, 200)
        self.assertIsNone(self.client.get("/auth/me").get_json()["user"])

    def test_same_user_is_not_duplicated(self):
        self.post("/auth/telegram", {"telegram": widget_payload()})
        self.post("/auth/telegram", {"telegram": widget_payload(first_name="Alijon")})
        with app.app.app_context():
            from community import get_db
            rows = get_db().execute("SELECT full_name FROM users WHERE auth_provider = 'telegram'").fetchall()
        self.assertEqual([row[0] for row in rows], ["Alijon Valiyev"])

    def test_forged_or_stale_data_is_rejected(self):
        forged = widget_payload()
        forged["id"] = 1  # imzodan keyin ōzgartirilgan
        self.assertEqual(self.post("/auth/telegram", {"telegram": forged}).status_code, 403)
        wrong_token = widget_payload(token="999:other-bot")
        self.assertEqual(self.post("/auth/telegram", {"telegram": wrong_token}).status_code, 403)
        stale = widget_payload(auth_date=int(time.time()) - 3 * 86400)
        self.assertEqual(self.post("/auth/telegram", {"telegram": stale}).status_code, 403)
        self.assertEqual(self.post("/auth/telegram", {"telegram": "x"}).status_code, 403)
        self.assertIsNone(self.client.get("/auth/me").get_json()["user"])

    def test_html_in_telegram_name_is_stripped_and_bad_avatar_dropped(self):
        payload = widget_payload(first_name="<script>x</script>Bek", photo_url="javascript:alert(1)")
        self.post("/auth/telegram", {"telegram": payload})
        user = self.client.get("/auth/me").get_json()["user"]
        self.assertEqual(user["name"], "Bek Valiyev")
        self.assertEqual(user["avatar"], "")

    def test_webapp_init_data(self):
        response = self.post("/auth/telegram", {"init_data": webapp_init_data()})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.get("/auth/me").get_json()["user"]["name"], "Malika")
        bad = webapp_init_data(token="1:other")
        self.assertEqual(self.post("/auth/telegram", {"init_data": bad}).status_code, 403)
        old = webapp_init_data(auth_date=int(time.time()) - 5 * 86400)
        self.assertEqual(self.post("/auth/telegram", {"init_data": old}).status_code, 403)

    def test_disabled_without_token(self):
        app.app.config["BOT_TOKEN"] = ""
        self.assertEqual(self.post("/auth/telegram", {"telegram": widget_payload()}).status_code, 404)
        self.assertFalse(self.client.get("/auth/me").get_json()["providers"]["telegram"])


class GoogleAuthTests(SecurityTestCase):
    def setUp(self):
        super().setUp()
        self.original_exchange = auth.exchange_google_code
        self.claims = {}
        auth.exchange_google_code = lambda code, verifier: {"id_token": fake_id_token(self.claims)}

    def tearDown(self):
        auth.exchange_google_code = self.original_exchange
        super().tearDown()

    def start(self, next_url="/ru/kitob/"):
        response = self.client.get("/auth/google", query_string={"next": next_url})
        self.assertEqual(response.status_code, 302)
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(response.headers["Location"]).query)
        self.assertEqual(query["code_challenge_method"], ["S256"])
        self.assertTrue(query["redirect_uri"][0].endswith("/auth/google/callback"))
        return query["state"][0], query["nonce"][0]

    def test_full_login(self):
        state, nonce = self.start()
        self.claims = {"iss": "https://accounts.google.com", "aud": "client-123.apps.googleusercontent.com",
                       "sub": "1099", "exp": time.time() + 300, "nonce": nonce, "name": "Aziza <i>K</i>",
                       "picture": "https://lh3.googleusercontent.com/a/photo"}
        response = self.client.get("/auth/google/callback", query_string={"state": state, "code": "abc"})
        self.assertEqual(response.headers["Location"], "/ru/kitob/")
        user = self.client.get("/auth/me").get_json()["user"]
        self.assertEqual((user["provider"], user["name"]), ("google", "Aziza K"))

    def test_wrong_state_audience_or_nonce_fails(self):
        cases = (
            ("bad-state", {}),
            (None, {"aud": "someone-else"}),
            (None, {"nonce": "replayed"}),
            (None, {"exp": time.time() - 10}),
            (None, {"iss": "https://evil.example"}),
        )
        for bad_state, override in cases:
            with self.subTest(override=override, state=bad_state):
                state, nonce = self.start()
                self.claims = {"iss": "accounts.google.com", "aud": "client-123.apps.googleusercontent.com",
                               "sub": "1", "exp": time.time() + 300, "nonce": nonce, **override}
                response = self.client.get("/auth/google/callback", query_string={"state": bad_state or state, "code": "c"})
                self.assertTrue(response.headers["Location"].endswith("#login-error"))
                self.assertIsNone(self.client.get("/auth/me").get_json()["user"])

    def test_open_redirect_is_blocked(self):
        for evil in ("//evil.com", "https://evil.com", "/\\evil.com", "javascript:alert(1)"):
            self.assertEqual(auth.safe_next(evil), "/")
        state, nonce = self.start("//evil.com/")
        self.claims = {"iss": "accounts.google.com", "aud": "client-123.apps.googleusercontent.com",
                       "sub": "5", "exp": time.time() + 300, "nonce": nonce}
        response = self.client.get("/auth/google/callback", query_string={"state": state, "code": "c"})
        self.assertEqual(response.headers["Location"], "/")


class ExamIntegrityTests(SecurityTestCase):
    def test_attempt_is_linked_to_user_and_client_score_is_ignored(self):
        self.post("/auth/telegram", {"telegram": widget_payload()})
        start = self.post("/api/exam/start", {"level": "beginner", "name": "Ali Valiyev", "lang": "uz"})
        self.assertEqual(start.status_code, 201)
        attempt = start.get_json()["attempt"]
        result = self.post(f"/api/exam/{attempt}/submit",
                           {"answers": [], "points": 999, "percent": 100, "passed": True}).get_json()
        self.assertFalse(result["passed"])
        self.assertEqual(result["percent"], 0)
        with app.app.app_context():
            from community import get_db
            row = get_db().execute("SELECT user_id FROM exam_attempts WHERE id = ?", (attempt,)).fetchone()
        self.assertIsNotNone(row["user_id"])


if __name__ == "__main__":
    unittest.main()
