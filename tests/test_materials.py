"""Qōşimça materiallar: ma’lumot tōḡriligi, sahifa, dars bloki va video xavfsizligi."""

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import app  # noqa: E402
import materials  # noqa: E402


class MaterialsDataTests(unittest.TestCase):
    def test_every_lesson_has_materials(self):
        keys = {lesson["key"] for lesson in app.BOOK["lessons"]}
        self.assertEqual(set(materials.DATA["lessons"]), keys)
        for key in keys:
            self.assertGreaterEqual(len(materials.for_lesson(key, "uz")), 2, key)

    def test_every_grade_level_has_materials(self):
        for grade in app.GRADES:
            self.assertTrue(materials.for_grade(grade["level"], "uz"), grade["n"])

    def test_videos_use_privacy_enhanced_player(self):
        for item in materials.DATA["items"].values():
            if item["kind"] in ("video", "playlist", "series"):
                self.assertTrue(item["embed"].startswith("https://www.youtube-nocookie.com/embed/"), item["id"])
            if item.get("link"):
                self.assertTrue(item["link"].startswith("https://"), item["id"])

    def test_both_uzbek_and_international_research(self):
        groups = {item["group"] for item in materials.DATA["items"].values()}
        self.assertTrue({"video", "books", "research_uz", "research_world"} <= groups)
        uz = [i for i in materials.DATA["items"].values() if i["group"] == "research_uz"]
        self.assertTrue(all(i.get("doi") for i in uz))

    def test_current_language_comes_first(self):
        items = materials.for_lesson("04-sikllar/for-sikli", "en")
        self.assertEqual(items[0]["lang"], "en")
        self.assertEqual(materials.for_lesson("04-sikllar/for-sikli", "uz")[0]["lang"], "uz")

    def test_bad_data_is_rejected(self):
        data = json.loads((ROOT / "content" / "materials.json").read_text(encoding="utf-8"))
        data["items"][0] = {**data["items"][0], "kind": "video", "youtube": "bad id"}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "m.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(materials.MaterialsError):
                materials.load(path)


class MaterialsPageTests(unittest.TestCase):
    def setUp(self):
        app.app.config["LOGIN_REQUIRED"] = False
        self.client = app.app.test_client()

    def test_page_lists_all_groups_in_three_languages(self):
        for lang in ("uz", "ru", "en"):
            with self.subTest(lang=lang):
                response = self.client.get(f"/{lang}/qoshimcha-materiallar/")
                self.assertEqual(response.status_code, 200)
                html = response.get_data(as_text=True)
                for group in ("video", "books", "research_uz", "research_world"):
                    self.assertIn(f'id="mat-{group}"', html)
                self.assertIn("doi.org/10.67780/", html)
                self.assertIn("i.ytimg.com/vi/", html)
                self.assertNotIn("<iframe", html)  # pleyer faqat bosilganda yuklanadi

    def test_lesson_and_grade_pages_show_deeper_block(self):
        lesson = self.client.get("/uz/kitob/03-shartlar/if-else/").get_data(as_text=True)
        self.assertIn("mat-deeper", lesson)
        self.assertIn("if-elif-else", lesson)
        grade = self.client.get("/ru/sinflar/2/").get_data(as_text=True)
        self.assertIn("mat-deeper", grade)

    def test_csp_allows_only_nocookie_player(self):
        csp = self.client.get("/uz/qoshimcha-materiallar/").headers["Content-Security-Policy"]
        frame_src = re.search(r"frame-src ([^;]+)", csp).group(1).split()
        self.assertIn("https://www.youtube-nocookie.com", frame_src)
        self.assertNotIn("https://www.youtube.com", frame_src)

    def test_menu_and_sitemap(self):
        self.assertIn('href="/uz/qoshimcha-materiallar/"', self.client.get("/uz/").get_data(as_text=True))
        self.assertIn("/en/qoshimcha-materiallar/", self.client.get("/sitemap.xml").get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
