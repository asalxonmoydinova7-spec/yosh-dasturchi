"""Loyiha_Hisoboti.docx — loyiha bo‘yicha bajarilgan ishlar hisobotini yaratish va davom ettirish.

Hujjat faqat to‘ldirib boriladi (append): mavjud yozuvlar hech qachon o‘chirilmaydi yoki qayta yozilmaydi.
Fayl hali yo‘q bo‘lsa, u yaratiladi va 1-bob (shu kungacha bajarilgan ishlar, tools/report_history.py)
yoziladi. Keyingi har bir ish 2-bobning oxiriga “2.N.” raqamli yangi bo‘lim sifatida qo‘shiladi.

Ishlatish (loyiha ildizidan):

    # Yangi ish — sarlavha va batafsil tavsif bilan (asosiy usul)
    python tools/update_report.py --title "Bosqich nomi" --text "Nima qilindi..." --text "Qanday ishlaydi..."
        [--files "app.py, auth.py"] [--commit HEAD]

    # Tavsif fayldan (har xatboshi — alohida qator; “- ” bilan boshlangan qatorlar — ro‘yxat)
    python tools/update_report.py --title "..." --text-file tavsif.txt

    # Hisobotga hali yozilmagan barcha git commit’larini avtomatik qo‘shish
    python tools/update_report.py --from-git

    # Faqat hujjatni yaratish (mavjud bo‘lsa — hech narsa qilinmaydi)
    python tools/update_report.py --init

--files berilmasa: --commit bo‘lsa — shu commit’dagi fayllar, aks holda — git’dagi saqlanmagan o‘zgarishlar.
Qaysi commit’lar yozilgani hujjat xususiyatlarida (File → Info → Comments) saqlanadi, shuning uchun
bir commit ikki marta yozilmaydi.
"""

import argparse
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

try:
    from docx import Document
    from docx.enum.section import WD_ORIENT  # noqa: F401 — python-docx mavjudligini tekshirish
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor
except ImportError:  # pragma: no cover
    sys.exit("python-docx o‘rnatilmagan. O‘rnatish: pip install python-docx")

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "Loyiha_Hisoboti.docx"
FONT = "Times New Roman"
COMMITS_MARK = "yd-report-commits:"
JOURNAL_PREFIX = "2."
JOURNAL_HEADING = "2-BOB. KEYINGI BAJARILGAN ISHLAR JURNALI"

sys.path.insert(0, str(Path(__file__).resolve().parent))


# ---------------------------------------------------------------- matn
_LATIN = [
    ("Ō", "O‘"), ("ō", "o‘"), ("Ḡ", "G‘"), ("ḡ", "g‘"),
    ("Ş", "Sh"), ("ş", "sh"), ("Ç", "Ch"), ("ç", "ch"),
]


def to_standard_latin(text):
    """Loyihadagi yangilangan yozuv (ō, ḡ, ş, ç) → standart o‘zbek lotin yozuvi (o‘, g‘, sh, ch)."""
    text = str(text or "")
    # Bosh harflardan iborat so‘zlarda: “ŞART” → “SHART”
    text = re.sub(r"Ş(?=[A-ZŌḠŞÇ])", "SH", text)
    text = re.sub(r"Ç(?=[A-ZŌḠŞÇ])", "CH", text)
    for old, new in _LATIN:
        text = text.replace(old, new)
    return text


# ---------------------------------------------------------------- git
def git(*args):
    try:
        result = subprocess.run(
            ["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", check=True
        )
    except (OSError, subprocess.CalledProcessError):
        return ""
    return result.stdout.strip()


def commit_info(ref):
    """(qisqa hash, sana, sarlavha, matn qatorlari, fayllar) yoki None."""
    raw = git("show", "-s", "--format=%h%x1f%ad%x1f%s%x1f%b", "--date=format:%d.%m.%Y %H:%M", ref)
    if not raw:
        return None
    short, date, subject, body = (raw.split("\x1f") + ["", "", "", ""])[:4]
    lines = [line.rstrip() for line in body.splitlines() if line.strip() and not line.startswith("Co-Authored-By")]
    files = git("show", "--name-only", "--format=", ref).splitlines()
    return short, date, subject, lines, [f for f in files if f.strip()]


def uncommitted_files():
    files = []
    for line in git("status", "--porcelain").splitlines():
        path = line[3:].strip().strip('"')
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        if path and not path.startswith("Loyiha_Hisoboti"):
            files.append(path)
    return files


# ---------------------------------------------------------------- formatlash
def _set_font(run, size=None, bold=None, italic=None, color=None):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def _style_document(doc):
    section = doc.sections[0]
    section.page_height, section.page_width = Cm(29.7), Cm(21)
    section.left_margin, section.right_margin = Cm(3), Cm(1.5)
    section.top_margin, section.bottom_margin = Cm(2), Cm(2)

    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(14)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    fmt = normal.paragraph_format
    fmt.line_spacing = 1.5
    fmt.space_after = Pt(0)
    fmt.first_line_indent = Cm(1.25)
    fmt.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for name, size in (("Heading 1", 16), ("Heading 2", 14), ("Title", 18)):
        style = doc.styles[name]
        style.font.name = FONT
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)
        rpr = style.element.get_or_add_rPr()
        fonts = rpr.find(qn("w:rFonts"))
        if fonts is None:
            fonts = OxmlElement("w:rFonts")
            rpr.append(fonts)
        for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            fonts.set(qn(attr), FONT)
        pf = style.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.space_before = Pt(12)
        pf.space_after = Pt(6)
        pf.keep_with_next = True
        pf.line_spacing = 1.15
    doc.styles["Heading 1"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Sahifa raqami (pastki qism, markazda)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run()
    for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
        if kind:
            element = OxmlElement("w:fldChar")
            element.set(qn("w:fldCharType"), kind)
        else:
            element = OxmlElement("w:instrText")
            element.set(qn("xml:space"), "preserve")
            element.text = text
        run._r.append(element)
    _set_font(run, 12)


def add_heading(doc, text, level):
    return doc.add_heading(text, level=level)


def add_paragraph(doc_or_cell, text, *, indent=True, italic=False, size=None, align=None, bold=False):
    paragraph = doc_or_cell.add_paragraph()
    if not indent:
        paragraph.paragraph_format.first_line_indent = Cm(0)
    if align is not None:
        paragraph.alignment = align
    _set_font(paragraph.add_run(text), size, bold=bold, italic=italic)
    return paragraph


def add_bullets(doc_or_cell, items, size=None):
    for item in items:
        paragraph = doc_or_cell.add_paragraph()
        fmt = paragraph.paragraph_format
        fmt.first_line_indent = Cm(-0.6)
        fmt.left_indent = Cm(1.25 if size is None else 0.6)
        _set_font(paragraph.add_run("– " + item), size)


def _shade(cell, color):
    props = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:val"), "clear")
    shading.set(qn("w:color"), "auto")
    shading.set(qn("w:fill"), color)
    props.append(shading)


def _cell_text(cell, text, *, bold=False, size=12, align=WD_ALIGN_PARAGRAPH.LEFT):
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.first_line_indent = Cm(0)
    paragraph.paragraph_format.line_spacing = 1.0
    paragraph.alignment = align
    _set_font(paragraph.add_run(text), size, bold=bold)


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for cell, header in zip(table.rows[0].cells, headers):
        _cell_text(cell, header, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
        _shade(cell, "D9E2F3")
    for row in rows:
        cells = table.add_row().cells
        for cell, value in zip(cells, row):
            _cell_text(cell, str(value))
    doc.add_paragraph()
    return table


def _render_block(doc, block):
    kind = block[0]
    if kind == "h2":
        add_heading(doc, block[1], 2)
    elif kind == "p":
        add_paragraph(doc, block[1])
    elif kind == "list":
        add_bullets(doc, block[1])
    elif kind == "table":
        add_table(doc, block[1], block[2])
    elif kind == "note":
        add_paragraph(doc, block[1], italic=True)


# ---------------------------------------------------------------- yozilgan commit’lar (hujjat xususiyatida)
def recorded_commits(doc):
    text = doc.core_properties.comments or ""
    if COMMITS_MARK not in text:
        return set()
    return set(text.split(COMMITS_MARK, 1)[1].split())


def remember_commits(doc, commits):
    known = recorded_commits(doc) | {c[:7] for c in commits if c}
    doc.core_properties.comments = COMMITS_MARK + " " + " ".join(sorted(known))


def _is_recorded(doc, short):
    return any(short.startswith(h) or h.startswith(short) for h in recorded_commits(doc))


# ---------------------------------------------------------------- hujjat
def create_document():
    import report_history  # noqa: PLC0415

    doc = Document()
    _style_document(doc)
    props = doc.core_properties
    props.title = "“Yosh dasturchi” platformasi — loyiha hisoboti"
    props.subject = "Bitiruv malakaviy ishi: bajarilgan ishlar hisoboti"
    props.language = "uz-Latn-UZ"

    for text, size in (
        ("“YOSH DASTURCHI” INTERAKTIV ELEKTRON TA’LIM PLATFORMASI", 18),
        ("Bitiruv malakaviy ishi bo‘yicha loyiha hisoboti", 15),
    ):
        add_paragraph(doc, text, indent=False, size=size, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_paragraph(doc, f"Hisobot yaratilgan sana: {datetime.now():%d.%m.%Y}", indent=False,
                  align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, size=12)
    add_paragraph(doc,
                  "Ushbu hujjat avtomatik yuritiladi (tools/update_report.py): 1-bobda loyiha boshlanganidan "
                  "hisobot yaratilgan kungacha bajarilgan ishlar jamlangan, 2-bobga esa har bir keyingi o‘zgarish "
                  "sana va vaqti, bosqich nomi hamda batafsil texnik tavsifi bilan xronologik tartibda qo‘shib "
                  "boriladi. Avvalgi yozuvlar o‘chirilmaydi.", italic=True, size=12)

    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    add_heading(doc, "1-BOB. SHU KUNGACHA BAJARILGAN ISHLAR HISOBOTI", 1)
    for block in report_history.blocks():
        _render_block(doc, block)

    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    add_heading(doc, JOURNAL_HEADING, 1)
    add_paragraph(doc,
                  "Ushbu bobda 1-bobdan keyin bajarilgan har bir ish alohida yozuv sifatida keltiriladi. Har bir "
                  "yozuvda sana va vaqt, bosqich yoki funksiya nomi, batafsil texnik tavsif hamda qo‘shilgan yoki "
                  "o‘zgartirilgan fayllar ko‘rsatiladi.")
    remember_commits(doc, report_history.RECORDED_COMMITS)
    return doc


def next_entry_number(doc):
    numbers = [0]
    for paragraph in doc.paragraphs:
        if paragraph.style.name == "Heading 2":
            match = re.match(r"2\.(\d+)\.", paragraph.text.strip())
            if match:
                numbers.append(int(match.group(1)))
    return max(numbers) + 1


def _description_cell(cell, lines):
    """Tavsif: oddiy qatorlar — xatboshi, “- ” bilan boshlanganlar — ro‘yxat."""
    first = True
    for line in lines:
        line = line.strip()
        if not line:
            continue
        bullet = line.startswith(("- ", "* ", "• "))
        text = ("– " + line[2:].strip()) if bullet else line
        paragraph = cell.paragraphs[0] if first else cell.add_paragraph()
        first = False
        fmt = paragraph.paragraph_format
        fmt.first_line_indent = Cm(-0.4) if bullet else Cm(0)
        fmt.left_indent = Cm(0.4) if bullet else Cm(0)
        fmt.line_spacing = 1.0
        fmt.space_after = Pt(3)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        _set_font(paragraph.add_run(text), 12)
    if first:
        _cell_text(cell, "—")


def append_entry(doc, *, title, lines, files, when, commit=None):
    number = next_entry_number(doc)
    add_heading(doc, f"{JOURNAL_PREFIX}{number}. {title}", 2)
    table = doc.add_table(rows=0, cols=2)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    rows = [
        ("Sana va vaqt", when),
        ("Bosqich / funksiya nomi", title),
        ("Batafsil texnik tavsif", None),
        ("Qo‘shilgan yoki o‘zgartirilgan fayllar", ", ".join(files) if files else "—"),
    ]
    if commit:
        rows.append(("Git commit", commit))
    for label, value in rows:
        left, right = table.add_row().cells
        _cell_text(left, label, bold=True)
        _shade(left, "EDF2F9")
        if value is None:
            _description_cell(right, lines)
        else:
            _cell_text(right, value)
    for row in table.rows:
        row.cells[0].width, row.cells[1].width = Cm(5), Cm(11.5)
    doc.add_paragraph()
    return number


def save(doc):
    """Avval vaqtinchalik faylga, keyin almashtirish — yozish uzilsa ham eski hisobot buzilmaydi."""
    handle, temp = tempfile.mkstemp(suffix=".docx", dir=REPORT.parent)
    os.close(handle)
    try:
        doc.save(temp)
        os.replace(temp, REPORT)
    except PermissionError:
        os.unlink(temp)
        sys.exit(f"{REPORT.name} yopiq emas (Word’da ochiq). Faylni yopib, qayta ishga tushiring.")
    except BaseException:
        if os.path.exists(temp):
            os.unlink(temp)
        raise


def open_report():
    if REPORT.exists():
        return Document(str(REPORT)), False
    return create_document(), True


# ---------------------------------------------------------------- buyruq qatori
def main(argv=None):
    parser = argparse.ArgumentParser(description="Loyiha_Hisoboti.docx ni yaratish va davom ettirish (append).")
    parser.add_argument("--title", help="Bosqich yoki funksiya nomi")
    parser.add_argument("--text", action="append", default=[], help="Tavsif xatboshisi (bir necha marta berish mumkin)")
    parser.add_argument("--text-file", help="Tavsif yozilgan UTF-8 matn fayli")
    parser.add_argument("--files", help="Fayllar, vergul bilan ajratilgan")
    parser.add_argument("--commit", help="Bog‘liq git commit (masalan, HEAD)")
    parser.add_argument("--from-git", action="store_true", help="Hisobotga yozilmagan barcha commit’larni qo‘shish")
    parser.add_argument("--init", action="store_true", help="Faqat hujjatni yaratish (mavjud bo‘lsa — o‘zgarmaydi)")
    args = parser.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    doc, created = open_report()
    added = []

    if args.title:
        lines = [line for text in args.text for line in text.splitlines()]
        if args.text_file:
            lines += Path(args.text_file).read_text(encoding="utf-8").splitlines()
        info = commit_info(args.commit) if args.commit else None
        if args.commit and info is None:
            sys.exit(f"Commit topilmadi: {args.commit}")
        if args.files:
            files = [f.strip() for f in args.files.split(",") if f.strip()]
        elif info:
            files = info[4]
        else:
            files = uncommitted_files()
        number = append_entry(
            doc, title=args.title.strip(), lines=lines or ["—"], files=files,
            when=f"{datetime.now():%d.%m.%Y %H:%M}", commit=info[0] if info else None,
        )
        if info:
            remember_commits(doc, [info[0]])
        added.append(f"2.{number}. {args.title.strip()}")
    elif args.from_git:
        for full in git("log", "--reverse", "--format=%H").splitlines():
            info = commit_info(full)
            if info is None or _is_recorded(doc, info[0]):
                continue
            short, date, subject, body, files = info
            number = append_entry(
                doc, title=to_standard_latin(subject), lines=[to_standard_latin(line) for line in body] or ["—"],
                files=files, when=date, commit=short,
            )
            remember_commits(doc, [short])
            added.append(f"2.{number}. {to_standard_latin(subject)}")
    elif not args.init and not created:
        parser.print_help()
        return 1

    if created or added:
        save(doc)
    if created:
        print(f"Yaratildi: {REPORT.name} (1-bob — shu kungacha bajarilgan ishlar)")
    for line in added:
        print(f"Qo‘shildi: {line}")
    if not created and not added:
        print("Yangi yozuv yo‘q — hisobot o‘zgarmadi.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
