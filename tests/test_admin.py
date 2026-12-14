"""Admin paneli: login/parol, kiriş-çiqiş jurnali, foydalanuvçilar va ma’lumotlarni boşqariş."""

import sqlite3
import sys
import unittest
from pathlib import Path

from werkzeug.security import generate_password_hash

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import admin  # noqa: E402
import app  # noqa: E402
import security  # noqa: E402
from test_security import SecurityTestCase, widget_payload  # noqa: E402

ADMIN_USER, ADMIN_PASS = "boss_admin", "juda-maxfiy-parol-123"
HASH = generate_password_hash(ADMIN_PASS)


class AdminTestCase(SecurityTestCase):
    def setUp(self):
        super().setUp()
        app.app.config.update(ADMIN_USERNAME=ADMIN_USER, ADMIN_PASSWORD_HASH=HASH)
        admin._failures.clear()

    def sql(self, query, params=()):
        con = sqlite3.connect(app.app.config["DATABASE"])
        try:
            rows = con.execute(query, params).fetchall()
            con.commit()
            return rows
        finally:
            con.close()

    def form(self, url, **data):
        data.setdefault("csrf_token", self.token())
        return self.client.post(url, data=data)

    def admin_login(self, username=ADMIN_USER, password=ADMIN_PASS):
        return self.form("/admin/login", username=username, password=password)


class AccessTests(AdminTestCase):
    def test_panel_does_not_exist_without_credentials(self):
        app.app.config.update(ADMIN_USERNAME="", ADMIN_PASSWORD_HASH="")
        self.assertEqual(self.client.get("/admin/").status_code, 404)
        self.assertEqual(self.client.get("/admin/login").status_code, 404)

    def test_pages_require_admin_login(self):
        for url in ("/admin/", "/admin/users", "/admin/reviews", "/admin/certificates", "/admin/users.csv"):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302, url)
            self.assertIn("/admin/login", response.headers["Location"])

    def test_admin_login_is_not_behind_the_user_gate(self):
        app.app.config["LOGIN_REQUIRED"] = True
        response = self.client.get("/admin/login")
        self.assertEqual(response.status_code, 200)
        self.assertIn('name="password"', response.get_data(as_text=True))

    def test_wrong_password_and_username(self):
        self.assertEqual(self.admin_login(password="notogri").status_code, 401)
        self.assertEqual(self.admin_login(username="boshqa").status_code, 401)
        self.assertEqual(self.client.get("/admin/").status_code, 302)
        self.assertEqual(self.sql("SELECT COUNT(*) FROM admin_log WHERE action = 'login_failed'")[0][0], 2)

    def test_login_logout(self):
        response = self.admin_login()
        self.assertEqual(response.status_code, 302)
        page = self.client.get("/admin/")
        self.assertEqual(page.status_code, 200)
        self.assertEqual(page.headers["Cache-Control"], "no-store")
        self.assertIn("noindex", page.headers["X-Robots-Tag"])
        self.form("/admin/logout")
        self.assertEqual(self.client.get("/admin/").status_code, 302)

    def test_login_form_needs_csrf(self):
        response = self.client.post("/admin/login", data={"username": ADMIN_USER, "password": ADMIN_PASS})
        self.assertEqual(response.status_code, 302)
        self.assertIn("why=expired", response.headers["Location"])
        self.assertIn("Sahifa eskirgan", self.client.get(response.headers["Location"]).get_data(as_text=True))
        self.assertEqual(self.client.get("/admin/").status_code, 302)

    def test_phone_keyboard_capital_letter_and_space_are_accepted(self):
        response = self.admin_login(username=" " + ADMIN_USER.capitalize() + " ")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get("/admin/").status_code, 200)

    def test_login_inputs_disable_autocapitalize(self):
        html = self.client.get("/admin/login").get_data(as_text=True)
        self.assertEqual(html.count('autocapitalize="none"'), 2)
        self.assertIn("data-pass-toggle", html)

    def test_next_cannot_leave_the_panel(self):
        self.token()
        response = self.client.post("/admin/login?next=//evil.example/x", data={
            "username": ADMIN_USER, "password": ADMIN_PASS, "csrf_token": self.token()})
        self.assertTrue(response.headers["Location"].endswith("/admin/"))

    def test_lockout_after_many_failures(self):
        for _ in range(admin.FAIL_LIMIT):
            self.admin_login(password="xato")
        response = self.admin_login()
        self.assertEqual(response.status_code, 401)
        self.assertIn("15 daqiqadan", response.get_data(as_text=True))

    def test_login_page_is_rate_limited(self):
        app.app.config.update(RATELIMIT_ENABLED=True, RATE_LIMIT_ADMIN=2)
        security.limiter.reset()
        responses = [self.admin_login(password="xato") for _ in range(3)]
        self.assertEqual(responses[-1].status_code, 302)
        self.assertIn("why=wait", responses[-1].headers["Location"])

    def test_changing_the_password_ends_admin_sessions(self):
        self.admin_login()
        app.app.config["ADMIN_PASSWORD_HASH"] = generate_password_hash("yangi-parol-456789")
        self.assertEqual(self.client.get("/admin/").status_code, 302)


class DataTests(AdminTestCase):
    def setUp(self):
        super().setUp()
        # Foydalanuvçi Telegram orqali kirib-çiqadi
        self.post("/auth/telegram", {"telegram": widget_payload(id=555, first_name="Ali", last_name="Valiyev",
                                                                 username="ali_coder")})
        self.post("/auth/logout")
        self.admin_login()
        self.uid = self.sql("SELECT id FROM users")[0][0]

    def test_users_list_shows_names_and_telegram_username(self):
        html = self.client.get("/admin/users").get_data(as_text=True)
        self.assertIn("Ali Valiyev", html)
        self.assertIn("@ali_coder", html)
        dashboard = self.client.get("/admin/").get_data(as_text=True)
        self.assertIn("Ali Valiyev", dashboard)

    def test_login_and_logout_are_recorded(self):
        events = [row[0] for row in self.sql("SELECT event FROM login_events ORDER BY id")]
        self.assertEqual(events, ["login", "logout"])
        html = self.client.get(f"/admin/users/{self.uid}").get_data(as_text=True)
        self.assertIn("Kirdi", html)
        self.assertIn("Çiqdi", html)

    def test_admin_session_survives_user_login_and_logout(self):
        self.post("/auth/telegram", {"telegram": widget_payload(id=555)})
        self.post("/auth/logout")
        self.assertEqual(self.client.get("/admin/").status_code, 200)

    def test_csv_export_is_safe(self):
        self.sql("UPDATE users SET full_name = '=HYPERLINK(1)' WHERE id = ?", (self.uid,))
        response = self.client.get("/admin/users.csv")
        self.assertEqual(response.status_code, 200)
        text = response.get_data(as_text=True)
        self.assertIn("'=HYPERLINK(1)", text)

    def test_blocked_user_cannot_log_in(self):
        self.form(f"/admin/users/{self.uid}/block")
        self.assertEqual(self.sql("SELECT blocked FROM users")[0][0], 1)
        response = self.post("/auth/telegram", {"telegram": widget_payload(id=555)})
        self.assertEqual(response.status_code, 403)
        self.form(f"/admin/users/{self.uid}/unblock")
        self.assertEqual(self.post("/auth/telegram", {"telegram": widget_payload(id=555)}).status_code, 200)

    def test_delete_user(self):
        self.form(f"/admin/users/{self.uid}/delete")
        self.assertEqual(self.sql("SELECT COUNT(*) FROM users")[0][0], 0)
        self.assertEqual(self.sql("SELECT COUNT(*) FROM login_events")[0][0], 0)
        self.assertEqual(self.sql("SELECT action FROM admin_log ORDER BY id DESC LIMIT 1")[0][0], "user_delete")

    def test_user_actions_need_csrf(self):
        response = self.client.post(f"/admin/users/{self.uid}/delete")
        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.sql("SELECT COUNT(*) FROM users")[0][0], 1)

    def test_hide_and_delete_review(self):
        self.sql("INSERT INTO reviews (target, rating, kind, name, text, lang, created_at) "
                 "VALUES ('site', 5, 'site', 'Vali', 'Zōr sayt', 'uz', '2026-12-01T10:00:00Z')")
        rid = self.sql("SELECT id FROM reviews")[0][0]
        self.assertIn("Zōr sayt", self.client.get("/admin/reviews").get_data(as_text=True))
        self.form(f"/admin/reviews/{rid}/hide")
        self.assertEqual(self.sql("SELECT hidden FROM reviews")[0][0], 1)
        self.form(f"/admin/reviews/{rid}/delete")
        self.assertEqual(self.sql("SELECT COUNT(*) FROM reviews")[0][0], 0)

    def test_delete_message(self):
        self.sql("INSERT INTO messages (name, contact, topic, text, lang, created_at) "
                 "VALUES ('Ali', '@ali', 'savol', 'Salom', 'uz', '2026-12-01T10:00:00Z')")
        mid = self.sql("SELECT id FROM messages")[0][0]
        self.assertIn("Salom", self.client.get("/admin/messages").get_data(as_text=True))
        self.form(f"/admin/messages/{mid}/delete")
        self.assertEqual(self.sql("SELECT COUNT(*) FROM messages")[0][0], 0)

    def test_delete_certificate(self):
        self.sql("INSERT INTO certificates (id, attempt_id, name, level, points, max_points, percent, lang, issued_at) "
                 "VALUES ('YD-TEST-0001', 'a1', 'Ali Valiyev', 'beginner', 9, 10, 90, 'uz', '2026-12-01T10:00:00Z')")
        html = self.client.get("/admin/certificates?q=yd-test").get_data(as_text=True)
        self.assertIn("YD-TEST-0001", html)
        self.form("/admin/certificates/YD-TEST-0001/delete")
        self.assertEqual(self.sql("SELECT COUNT(*) FROM certificates")[0][0], 0)

    def test_back_redirect_stays_in_panel(self):
        self.sql("INSERT INTO messages (name, contact, topic, text, lang, created_at) "
                 "VALUES ('Ali', '@ali', 'savol', 'Salom', 'uz', '2026-12-01T10:00:00Z')")
        mid = self.sql("SELECT id FROM messages")[0][0]
        response = self.form(f"/admin/messages/{mid}/delete", back="https://evil.example/")
        self.assertTrue(response.headers["Location"].endswith("/admin/messages"))

    def test_every_page_renders(self):
        for url in ("/admin/", "/admin/users", "/admin/users?q=ali&provider=telegram", f"/admin/users/{self.uid}",
                    "/admin/events", "/admin/events?event=login", "/admin/reviews?status=hidden", "/admin/messages",
                    "/admin/certificates", "/admin/attempts", "/admin/log", "/admin/users?page=abc"):
            self.assertEqual(self.client.get(url).status_code, 200, url)


if __name__ == "__main__":
    unittest.main()


class DashboardTests(AdminTestCase):
    def setUp(self):
        super().setUp()
        self.post("/auth/telegram", {"telegram": widget_payload(id=901, first_name="Malika", username="malika_uz")})
        self.admin_login()

    def test_admin_button_only_for_admin(self):
        self.assertTrue(self.client.get("/auth/me").get_json()["admin"])
        self.form("/admin/logout")
        self.assertFalse(self.client.get("/auth/me").get_json()["admin"])
        self.assertIn("data-auth-admin", self.client.get("/uz/").get_data(as_text=True))

    def test_dashboard_has_charts_and_online_block(self):
        html = self.client.get("/admin/").get_data(as_text=True)
        self.assertIn("Faollik — oxirgi 30 kun", html)
        self.assertEqual(html.count('class="hit"'), admin.ACTIVITY_DAYS)
        self.assertIn("Jadval kōrinişida", html)
        self.assertIn("Malika", html)  # hozir saytda
        self.assertIn("Kiriş usuli", html)
        online = self.client.get("/admin/online")
        self.assertEqual(online.status_code, 200)
        self.assertIn("Malika", online.get_data(as_text=True))

    def test_learning_stats_from_progress(self):
        uid = self.sql("SELECT id FROM users")[0][0]
        lesson = next(iter(app.app.config["YD_LESSONS"]))
        self.sql("INSERT INTO user_progress (user_id, data, updated_at) VALUES (?, ?, 0)",
                 (uid, '{"done": ["%s"], "stars": {"robot": [3, 2]}}' % lesson))
        html = self.client.get("/admin/").get_data(as_text=True)
        title = app.app.config["YD_LESSONS"][lesson]["title"]["uz"]
        self.assertIn(title, html)
        self.assertIn("⭐ 5", html)

    def test_badges_count_new_items_until_seen(self):
        self.sql("INSERT INTO messages (name, contact, topic, text, lang, created_at) "
                 "VALUES ('Ali', '@ali', 'savol', 'Salom', 'uz', '2026-12-01T10:00:00Z')")
        html = self.client.get("/admin/").get_data(as_text=True)
        self.assertIn('class="badge"', html)
        self.client.get("/admin/messages")
        self.client.get("/admin/users")
        html = self.client.get("/admin/").get_data(as_text=True)
        self.assertNotIn('class="badge"', html)

    def test_theme_script_has_nonce_and_confirm_dialog(self):
        html = self.client.get("/admin/").get_data(as_text=True)
        self.assertIn("data-confirm-dialog", html)
        self.assertIn("yd-admin-theme", html)


class BetaTests(AdminTestCase):
    def survey(self, **data):
        values = {"role": "pupil", "clarity": "4", "favorite": "games", "recommend": "yes", "missing": "Kōproq ōyin"}
        values.update(data)
        values.setdefault("csrf_token", self.token())
        return self.client.post("/uz/sorovnoma/", data=values)

    def test_beta_bar_and_footer_link(self):
        html = self.client.get("/uz/").get_data(as_text=True)
        self.assertIn("data-beta-bar", html)
        self.assertIn("/uz/sorovnoma/", html)
        app.app.config["BETA_MODE"] = False
        html = self.client.get("/uz/").get_data(as_text=True)
        self.assertNotIn("data-beta-bar", html)

    def test_survey_page_in_every_language(self):
        for lang in ("uz", "ru", "en"):
            response = self.client.get(f"/{lang}/sorovnoma/")
            self.assertEqual(response.status_code, 200, lang)
            self.assertIn('name="clarity"', response.get_data(as_text=True))

    def test_survey_is_saved_and_shown_in_admin(self):
        response = self.survey()
        self.assertEqual(response.status_code, 302)
        self.assertIn("sent=1", response.headers["Location"])
        row = self.sql("SELECT role, clarity, favorite, recommend, missing FROM survey_responses")[0]
        self.assertEqual(row, ("pupil", 4, "games", "yes", "Kōproq ōyin"))
        self.admin_login()
        html = self.client.get("/admin/survey").get_data(as_text=True)
        self.assertIn("Kōproq ōyin", html)
        self.assertIn("Maktab ōquvçisi", html)
        csv_text = self.client.get("/admin/survey.csv").get_data(as_text=True)
        self.assertIn("Kōproq ōyin", csv_text)
        rid = self.sql("SELECT id FROM survey_responses")[0][0]
        self.form(f"/admin/survey/{rid}/delete")
        self.assertEqual(self.sql("SELECT COUNT(*) FROM survey_responses")[0][0], 0)

    def test_survey_validation_and_csrf(self):
        self.client.get("/uz/?from=init")  # bazani yaratadi
        self.assertEqual(self.survey(clarity="9").status_code, 400)
        self.assertEqual(self.survey(role="hacker").status_code, 400)
        response = self.client.post("/uz/sorovnoma/", data={"role": "pupil", "clarity": "4", "favorite": "games",
                                                           "recommend": "yes"})
        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.sql("SELECT COUNT(*) FROM survey_responses")[0][0], 0)

    def test_tags_are_removed_from_comment(self):
        self.survey(missing="<script>alert(1)</script>Zōr")
        self.assertNotIn("<script>", self.sql("SELECT missing FROM survey_responses")[0][0])

    def test_logged_in_user_has_one_answer(self):
        self.post("/auth/telegram", {"telegram": widget_payload(id=321)})
        self.survey(clarity="2")
        self.survey(clarity="5")
        self.assertEqual(self.sql("SELECT clarity FROM survey_responses"), [(5,)])
        self.assertIn("avval javob bergansiz", self.client.get("/uz/sorovnoma/").get_data(as_text=True))

    def test_source_is_counted_and_saved_on_new_account(self):
        self.client.get("/uz/?from=Maktab5")
        self.client.get("/uz/?from=maktab5")  # şu sessiyada qayta sanalmaydi
        self.client.get("/uz/?from=<bad>")      # notōḡri belgi — e’tiborsiz
        self.assertEqual(self.sql("SELECT source, count FROM source_visits"), [("maktab5", 1)])
        self.post("/auth/telegram", {"telegram": widget_payload(id=777)})
        self.assertEqual(self.sql("SELECT source FROM users")[0][0], "maktab5")
        self.survey()
        self.assertEqual(self.sql("SELECT source FROM survey_responses")[0][0], "maktab5")
        self.admin_login()
        html = self.client.get("/admin/sources").get_data(as_text=True)
        self.assertIn("maktab5", html)
        self.assertIn("100%", html)  # 1 taşrif → 1 akkaunt
        users = self.client.get("/admin/users?source=maktab5").get_data(as_text=True)
        self.assertIn("Ali Valiyev", users)

    def test_source_counted_even_behind_login_gate(self):
        app.app.config["LOGIN_REQUIRED"] = True
        self.client.get("/uz/?from=telegram_guruh")
        self.assertEqual(self.sql("SELECT source FROM source_visits"), [("telegram_guruh",)])

    def test_existing_account_keeps_its_source(self):
        self.post("/auth/telegram", {"telegram": widget_payload(id=50)})
        self.post("/auth/logout")
        self.client.get("/uz/?from=instagram")
        self.post("/auth/telegram", {"telegram": widget_payload(id=50)})
        self.assertEqual(self.sql("SELECT source FROM users")[0][0], "")

    def test_link_maker(self):
        self.admin_login()
        html = self.client.get("/admin/sources?name=maktab_5").get_data(as_text=True)
        self.assertIn("/uz/?from=maktab_5", html)
        self.assertIn("/uz/sorovnoma/?from=maktab_5", html)
        self.assertIn("faqat lotin", self.client.get("/admin/sources?name=Ōq sinf").get_data(as_text=True))


class AdminButtonEverywhereTests(AdminTestCase):
    """Admin ōz akkauntida kirgan bōlsa — boşqa qurilma/brauzerda ham saytda “🛡 Admin” tugmasi (parol baribir sōraladi)."""

    def other_device(self, user_id=4242):
        client = app.app.test_client()
        client.get("/uz/")
        token = client.get_cookie("yd-csrf").value
        client.post("/auth/telegram", json={"telegram": widget_payload(id=user_id)}, headers={"X-CSRF-Token": token})
        return client

    def test_user_then_admin_login_marks_account(self):
        self.post("/auth/telegram", {"telegram": widget_payload()})
        self.admin_login()
        other = self.other_device()
        me = other.get("/auth/me").get_json()
        self.assertTrue(me["admin_link"])
        self.assertFalse(me["admin"])
        self.assertEqual(other.get("/admin/").status_code, 302)  # parol baribir kerak

    def test_admin_then_user_login_marks_account(self):
        self.admin_login()
        self.post("/auth/telegram", {"telegram": widget_payload()})
        self.assertTrue(self.other_device().get("/auth/me").get_json()["admin_link"])

    def test_other_users_do_not_see_button(self):
        self.post("/auth/telegram", {"telegram": widget_payload()})
        self.admin_login()
        me = self.other_device(user_id=777).get("/auth/me").get_json()
        self.assertFalse(me["admin_link"])

    def test_owner_mark_can_be_removed(self):
        self.post("/auth/telegram", {"telegram": widget_payload()})
        self.admin_login()
        uid = self.sql("SELECT id FROM users")[0][0]
        self.assertIn("sizning (admin) akkauntingiz", self.client.get(f"/admin/users/{uid}").get_data(as_text=True))
        self.form(f"/admin/users/{uid}/owner-off")
        self.assertFalse(self.other_device().get("/auth/me").get_json()["admin_link"])

    def test_sidebar_has_hidden_admin_link(self):
        html = self.client.get("/uz/kitob/").get_data(as_text=True)
        self.assertEqual(html.count("data-auth-admin"), 2)  # yuqori panel va ☰ menyu
