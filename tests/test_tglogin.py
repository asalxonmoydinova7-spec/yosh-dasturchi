"""Telegram bot orqali kiriş (telefon raqamsiz): havola → bot “Start” → “✅ Ha, kiraman” → sayt ōzi kiradi."""

import sqlite3
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import app  # noqa: E402
import auth  # noqa: E402
from test_security import SecurityTestCase, widget_payload  # noqa: E402

TG_USER = {"id": 5551234, "is_bot": False, "first_name": "Asal", "last_name": "Karimova", "username": "asal_coder"}


class BotLoginTests(SecurityTestCase):
    def setUp(self):
        super().setUp()
        with app.app.test_request_context():
            self.secret = auth.webhook_secret()
        self.update_id = 0

    def sql(self, query, params=()):
        con = sqlite3.connect(app.app.config["DATABASE"])
        try:
            rows = con.execute(query, params).fetchall()
            con.commit()
            return rows
        finally:
            con.close()

    def hook(self, update, secret=None):
        self.update_id += 1
        return self.client.post("/auth/telegram/webhook", json={"update_id": self.update_id, **update},
                                headers={"X-Telegram-Bot-Api-Secret-Token": self.secret if secret is None else secret})

    def start(self, token, user=TG_USER):
        return self.hook({"message": {"message_id": 1, "from": user, "chat": {"id": user["id"], "type": "private"},
                                      "text": f"/start login_{token}"}})

    def press(self, action, row_id, user=TG_USER):
        return self.hook({"callback_query": {"id": "cb1", "from": user, "data": f"{action}:{row_id}",
                                             "message": {"message_id": 2, "chat": {"id": user["id"]}}}})

    def link(self):
        data = self.post("/auth/telegram/link").get_json()
        token = data["url"].split("start=login_")[1]
        return data, token

    def check(self):
        return self.post("/auth/telegram/check").get_json()

    def test_full_flow_logs_in_this_browser(self):
        self.assertTrue(self.client.get("/auth/me").get_json()["providers"]["telegram_bot"])
        data, token = self.link()
        self.assertTrue(data["url"].startswith("https://t.me/test_bot?start=login_"))
        self.assertRegex(data["code"], r"^\d{4}$")
        self.assertEqual(self.check()["status"], "pending")
        self.assertEqual(self.start(token).status_code, 200)
        self.assertEqual(self.check()["status"], "started")
        row_id = self.sql("SELECT id FROM tg_logins")[0][0]
        self.press("ok", row_id)
        result = self.check()
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["user"]["name"], "Asal Karimova")
        me = self.client.get("/auth/me").get_json()
        self.assertEqual(me["user"]["name"], "Asal Karimova")
        self.assertEqual(self.sql("SELECT username FROM users")[0][0], "@asal_coder")
        self.assertEqual(self.sql("SELECT COUNT(*) FROM tg_logins WHERE status <> 'magic'")[0][0], 0)  # bir martalik
        self.assertEqual(self.sql("SELECT event FROM login_events"), [("login",)])

    def test_database_keeps_only_token_hash(self):
        _data, token = self.link()
        stored = self.sql("SELECT token_hash FROM tg_logins")[0][0]
        self.assertNotIn(token, stored)
        self.assertEqual(len(stored), 64)

    def test_webhook_requires_secret_header(self):
        _data, token = self.link()
        self.assertEqual(self.hook({"message": {}}, secret="wrong").status_code, 403)
        self.assertEqual(self.client.post("/auth/telegram/webhook", json={}).status_code, 403)
        self.assertEqual(self.sql("SELECT status FROM tg_logins")[0][0], "pending")

    def test_only_the_person_who_pressed_start_can_confirm(self):
        _data, token = self.link()
        self.start(token)
        row_id = self.sql("SELECT id FROM tg_logins")[0][0]
        stranger = {**TG_USER, "id": 999, "username": "begona_odam"}
        self.press("ok", row_id, user=stranger)
        self.assertEqual(self.check()["status"], "started")
        self.assertEqual(self.sql("SELECT COUNT(*) FROM users")[0][0], 0)

    def test_confirm_without_start_is_ignored(self):
        self.link()
        row_id = self.sql("SELECT id FROM tg_logins")[0][0]
        self.press("ok", row_id)
        self.assertEqual(self.check()["status"], "pending")

    def test_denied(self):
        _data, token = self.link()
        self.start(token)
        self.press("no", self.sql("SELECT id FROM tg_logins")[0][0])
        self.assertEqual(self.check()["status"], "denied")
        self.assertIsNone(self.client.get("/auth/me").get_json()["user"])

    def test_expired_link(self):
        _data, token = self.link()
        self.sql("UPDATE tg_logins SET created_at = ?", (time.time() - auth.TG_LINK_TTL - 5,))
        self.start(token)
        self.assertEqual(self.check()["status"], "expired")

    def test_link_from_another_browser_does_not_log_in_here(self):
        _data, token = self.link()
        self.start(token)
        self.press("ok", self.sql("SELECT id FROM tg_logins")[0][0])
        other = app.app.test_client()
        other.get("/uz/")
        self.assertEqual(other.post("/auth/telegram/check").get_json()["status"], "none")

    def test_blocked_user(self):
        self.post("/auth/telegram", {"telegram": widget_payload(id=TG_USER["id"])})
        self.post("/auth/logout")
        self.sql("UPDATE users SET blocked = 1")
        _data, token = self.link()
        self.start(token)
        self.press("ok", self.sql("SELECT id FROM tg_logins")[0][0])
        self.assertEqual(self.check()["status"], "blocked")
        self.assertIsNone(self.client.get("/auth/me").get_json()["user"])

    def test_existing_avatar_is_kept_and_source_saved(self):
        self.post("/auth/telegram", {"telegram": widget_payload(id=TG_USER["id"])})
        self.post("/auth/logout")
        avatar = self.sql("SELECT avatar_url FROM users")[0][0]
        self.assertTrue(avatar)
        _data, token = self.link()
        self.start(token)
        self.press("ok", self.sql("SELECT id FROM tg_logins")[0][0])
        self.check()
        self.assertEqual(self.sql("SELECT avatar_url, COUNT(*) FROM users"), [(avatar, 1)])

    def test_new_account_gets_source_from_browser(self):
        self.client.get("/uz/?from=maktab7")
        _data, token = self.link()
        self.start(token)
        self.press("ok", self.sql("SELECT id FROM tg_logins")[0][0])
        self.check()
        self.assertEqual(self.sql("SELECT source FROM users")[0][0], "maktab7")

    def test_plain_start_and_bad_payloads_do_not_crash(self):
        user = TG_USER
        for message in ({"from": user, "chat": {"id": 1, "type": "private"}, "text": "/start"},
                        {"from": user, "chat": {"id": 1, "type": "group"}, "text": "/start login_x"},
                        {"text": None}, {"from": "x", "chat": []}):
            self.assertEqual(self.hook({"message": message}).status_code, 200)
        self.assertEqual(self.hook({"callback_query": {"data": "ok:abc"}}).status_code, 200)

    def test_check_polling_is_not_limited_by_auth_rule(self):
        app.app.config.update(RATELIMIT_ENABLED=True, RATE_LIMIT_AUTH=3)
        self.link()
        codes = [self.post("/auth/telegram/check").status_code for _ in range(10)]
        self.assertTrue(all(code == 200 for code in codes))

    def test_disabled_without_https_site(self):
        app.app.config.update(TESTING=False, SITE_URL="http://localhost:5000")
        self.assertFalse(self.client.get("/auth/me").get_json()["providers"]["telegram_bot"])
        self.assertEqual(self.post("/auth/telegram/link").status_code, 404)


if __name__ == "__main__":
    unittest.main()


class MagicLinkTests(BotLoginTests):
    """Botdagi “🌐 Saytni oçiş” — bir martalik havola: istalgan brauzerda (Telegram ičidagisida ham) ōzi kiradi."""

    def setUp(self):
        super().setUp()
        self.sent = []
        self.saved_api = auth.bot_api
        auth.bot_api = lambda method, payload: self.sent.append((method, payload)) or {"ok": True}

    def tearDown(self):
        auth.bot_api = self.saved_api
        super().tearDown()

    def open_url(self):
        for _method, payload in reversed(self.sent):
            for row in (payload.get("reply_markup") or {}).get("inline_keyboard", []):
                for button in row:
                    if "/auth/telegram/open" in button.get("url", ""):
                        return button["url"].split("://", 1)[-1].split("/", 1)[1]
        self.fail("havola topilmadi")

    def fresh_client(self):
        client = app.app.test_client()
        client.get("/uz/")
        return client

    def test_open_site_button_after_confirm_logs_in_another_browser(self):
        _data, token = self.link()
        self.start(token)
        self.press("ok", self.sql("SELECT id FROM tg_logins WHERE status = 'started'")[0][0])
        url = "/" + self.open_url()
        other = self.fresh_client()
        response = other.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.headers["Location"].endswith("/uz/"))
        self.assertEqual(other.get("/auth/me").get_json()["user"]["name"], "Asal Karimova")
        # Bir marta: ikkinçi brauzer kira olmaydi
        third = self.fresh_client()
        response = third.get(url)
        self.assertIn("#login-expired", response.headers["Location"])
        self.assertIsNone(third.get("/auth/me").get_json()["user"])

    def test_plain_start_gives_one_tap_login(self):
        self.hook({"message": {"message_id": 1, "from": {**TG_USER, "language_code": "ru"},
                               "chat": {"id": TG_USER["id"], "type": "private"}, "text": "/start"}})
        url = "/" + self.open_url()
        self.assertIn("next=/ru/", url.replace("%2F", "/"))
        other = self.fresh_client()
        other.get(url)
        self.assertEqual(other.get("/auth/me").get_json()["user"]["name"], "Asal Karimova")
        self.assertEqual(self.sql("SELECT source FROM users")[0][0], "telegram_bot")

    def test_expired_and_fake_links(self):
        self.hook({"message": {"message_id": 1, "from": TG_USER, "chat": {"id": TG_USER["id"], "type": "private"},
                               "text": "/start"}})
        url = "/" + self.open_url()
        self.sql("UPDATE tg_logins SET created_at = ?", (time.time() - auth.TG_LINK_TTL - 5,))
        other = self.fresh_client()
        other.get(url)
        self.assertIsNone(other.get("/auth/me").get_json()["user"])
        self.assertIn("#login-expired", other.get("/auth/telegram/open?t=soxta&next=/uz/").headers["Location"])
        evil = other.get("/auth/telegram/open?t=x&next=//evil.example/")
        self.assertNotIn("evil.example", evil.headers["Location"])

    def test_blocked_user_gets_no_link(self):
        self.post("/auth/telegram", {"telegram": widget_payload(id=TG_USER["id"])})
        self.post("/auth/logout")
        self.sql("UPDATE users SET blocked = 1")
        self.hook({"message": {"message_id": 1, "from": TG_USER, "chat": {"id": TG_USER["id"], "type": "private"},
                               "text": "/start"}})
        self.assertEqual(self.sql("SELECT COUNT(*) FROM tg_logins WHERE status = 'magic'")[0][0], 0)
