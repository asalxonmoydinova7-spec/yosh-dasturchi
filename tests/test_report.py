"""tools/update_report.py: hisobot faqat to‘ldiriladi, eski yozuvlar o‘chmaydi."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

try:
    import docx  # noqa: F401
except ImportError:  # python-docx — faqat hisobot uchun, serverda shart emas
    docx = None


@unittest.skipIf(docx is None, "python-docx o‘rnatilmagan")
class ReportTests(unittest.TestCase):
    def setUp(self):
        import update_report

        self.mod = update_report
        self.tmp = tempfile.TemporaryDirectory()
        self.old = update_report.REPORT
        update_report.REPORT = Path(self.tmp.name) / "Loyiha_Hisoboti.docx"

    def tearDown(self):
        self.mod.REPORT = self.old
        self.tmp.cleanup()

    def headings(self):
        from docx import Document

        return [p.text for p in Document(str(self.mod.REPORT)).paragraphs if p.style.name == "Heading 2"]

    def test_entries_are_appended_and_never_removed(self):
        self.assertEqual(self.mod.main(["--init"]), 0)
        chapter_one = self.headings()
        self.assertTrue(chapter_one[0].startswith("1.1."))
        self.mod.main(["--title", "Birinchi ish", "--text", "Tavsif", "--text", "- band", "--files", "a.py"])
        self.mod.main(["--title", "Ikkinchi ish", "--text", "Yana"])
        self.assertEqual(self.headings(), chapter_one + ["2.1. Birinchi ish", "2.2. Ikkinchi ish"])
        self.mod.main(["--init"])  # mavjud hujjat qayta yaratilmaydi
        self.assertEqual(self.headings()[-1], "2.2. Ikkinchi ish")

    def test_standard_latin(self):
        self.assertEqual(self.mod.to_standard_latin("Ōyin tugagaç şart ŞART yōq ḡoya"),
                         "O‘yin tugagach shart SHART yo‘q g‘oya")


if __name__ == "__main__":
    unittest.main()
