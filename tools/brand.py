"""Brendni yangilaş: tanlangan logotipdan barça ikonalar va ulaşiş rasmlarini (OG) yaratiş.

    python tools/brand.py a          # A, B yoki C variant
    python tools/brand.py --preview  # static/brand/preview-*.png — uç variantni yonma-yon kōriş uçun

Nima qiladi:
- static/brand/logo-<v>.svg → static/icons/icon.svg (sarlavha, sertifikat, SVG favicon);
- icon-512.png, icon-192.png, favicon-32.png, apple-touch-icon.png, maskable-512.png;
- static/og/og-uz.png, og-ru.png, og-en.png (1200×630) — Telegram/Facebook’da havola rasmi.

Rasmlar Google Chrome (yoki Edge) “headless” rejimida çiziladi, ōlçam Pillow bilan kiçraytiriladi.
Chrome topilmasa, CHROME=… muhit ōzgaruvçisi bilan yōlini kōrsating.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
BRAND = ROOT / "static" / "brand"
ICONS = ROOT / "static" / "icons"
OG = ROOT / "static" / "og"
VARIANTS = {"a": "#4f46e5", "b": "#4f46e5", "c": "#1e3a8a"}   # maskable/apple ikonalar uçun orqa fon
CHROME_PATHS = (
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "google-chrome", "chromium", "chromium-browser",
)

OG_TEXT = {
    "uz": {"tag": "Elektron ōquv qōllanma · 1–11-sinflar", "cta": "Dasturlaşni ōynab va kōrib ōrganing",
           "chips": ["Python", "Scratch", "C++", "JavaScript", "🎮 Ōyinlar", "🏅 Sertifikat"]},
    "ru": {"tag": "Электронное учебное пособие · 1–11 классы", "cta": "Учим программирование через игру и анимации",
           "chips": ["Python", "Scratch", "C++", "JavaScript", "🎮 Игры", "🏅 Сертификат"]},
    "en": {"tag": "Interactive e-book · Grades 1–11", "cta": "Learn programming by playing and watching",
           "chips": ["Python", "Scratch", "C++", "JavaScript", "🎮 Games", "🏅 Certificate"]},
}


def chrome():
    candidates = [os.environ.get("CHROME")] + list(CHROME_PATHS)
    for candidate in filter(None, candidates):
        found = shutil.which(candidate) or (candidate if Path(candidate).is_file() else None)
        if found:
            return found
    sys.exit("Chrome/Edge topilmadi. CHROME=… muhit ōzgaruvçisini kōrsating.")


def screenshot(html, out, width, height, transparent=False):
    with tempfile.TemporaryDirectory() as folder:
        page = Path(folder) / "page.html"
        page.write_text(html, encoding="utf-8")
        args = [
            chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
            f"--window-size={width},{height}", f"--screenshot={out}", page.as_uri(),
        ]
        if transparent:
            args.insert(2, "--default-background-color=00000000")
        subprocess.run(args, check=True, capture_output=True, timeout=120)
    image = Image.open(out)
    if image.size != (width, height):  # ba’zi versiyalar oyna ōlçamini biroz boşqaça oladi
        image.crop((0, 0, width, height)).save(out)


def svg_page(svg, size, background="transparent", padding=0):
    inner = size - 2 * padding
    return (
        "<!doctype html><meta charset=utf-8><style>html,body{margin:0;background:%s}"
        "img{display:block;margin:%dpx;width:%dpx;height:%dpx}</style><img src='data:image/svg+xml;base64,%s'>"
        % (background, padding, inner, inner, __import__("base64").b64encode(svg.encode()).decode())
    )


def og_page(svg, lang, book):
    text = OG_TEXT[lang]
    title = book["title"][lang]
    subtitle = book["subtitle"][lang]
    chips = "".join(f"<span>{chip}</span>" for chip in text["chips"])
    logo = __import__("base64").b64encode(svg.encode()).decode()
    return f"""<!doctype html><meta charset=utf-8>
<style>
  html, body {{ margin: 0; width: 1200px; height: 630px; overflow: hidden; }}
  body {{ position: relative; font-family: 'Segoe UI', 'Helvetica Neue', Arial, sans-serif; color: #fff;
    background: radial-gradient(circle at 85% 15%, rgba(20,184,166,.55), transparent 45%), linear-gradient(135deg, #312e81 0%, #4f46e5 55%, #0f766e 100%); }}
  .dots {{ position: absolute; inset: 0; background-image: radial-gradient(rgba(255,255,255,.12) 1.5px, transparent 1.5px); background-size: 26px 26px; }}
  .wrap {{ position: absolute; inset: 70px 80px; display: flex; flex-direction: column; }}
  .head {{ display: flex; align-items: center; gap: 30px; }}
  .head img {{ width: 150px; height: 150px; border-radius: 36px; box-shadow: 0 20px 50px rgba(0,0,0,.35); }}
  .tag {{ font-size: 26px; font-weight: 600; opacity: .85; letter-spacing: .02em; }}
  h1 {{ margin: 6px 0 0; font-size: 92px; line-height: 1; font-weight: 800; letter-spacing: -.01em; }}
  .cta {{ margin-top: 48px; font-size: 44px; font-weight: 700; line-height: 1.2; max-width: 980px; }}
  .sub {{ margin-top: 14px; font-size: 25px; opacity: .85; max-width: 1000px; line-height: 1.35; }}
  .chips {{ margin-top: auto; display: flex; flex-wrap: wrap; gap: 12px; }}
  .chips span {{ padding: 9px 20px; border-radius: 999px; background: rgba(255,255,255,.16); border: 1.5px solid rgba(255,255,255,.3); font-size: 24px; font-weight: 700; }}
  .code {{ position: absolute; right: 70px; top: 64px; font: 700 34px Consolas, monospace; opacity: .22; }}
</style>
<div class="dots"></div>
<div class="code">print("{title}")</div>
<div class="wrap">
  <div class="head"><img src="data:image/svg+xml;base64,{logo}" alt=""><div><div class="tag">{text['tag']}</div><h1>{title}</h1></div></div>
  <div class="cta">{text['cta']}</div>
  <div class="sub">{subtitle}</div>
  <div class="chips">{chips}</div>
</div>"""


def build(variant):
    source = BRAND / f"logo-{variant}.svg"
    svg = source.read_text(encoding="utf-8")
    ICONS.mkdir(parents=True, exist_ok=True)
    OG.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, ICONS / "icon.svg")

    with tempfile.TemporaryDirectory() as folder:
        big = Path(folder) / "icon.png"
        screenshot(svg_page(svg, 512), big, 512, 512, transparent=True)
        image = Image.open(big).convert("RGBA")
        image.save(ICONS / "icon-512.png", optimize=True)
        image.resize((192, 192), Image.LANCZOS).save(ICONS / "icon-192.png", optimize=True)
        image.resize((32, 32), Image.LANCZOS).save(ICONS / "favicon-32.png", optimize=True)

        # Maskable va Apple: butun kvadrat tōldiriladi, belgi xavfsiz hududda (80%)
        full = Path(folder) / "maskable.png"
        screenshot(svg_page(svg, 512, VARIANTS[variant], 51), full, 512, 512)
        maskable = Image.open(full).convert("RGB")
        maskable.save(ICONS / "maskable-512.png", optimize=True)
        apple = Path(folder) / "apple.png"
        screenshot(svg_page(svg, 180, VARIANTS[variant], 12), apple, 180, 180)
        Image.open(apple).convert("RGB").save(ICONS / "apple-touch-icon.png", optimize=True)

        book = json.loads((ROOT / "content" / "book.json").read_text(encoding="utf-8"))
        for lang in OG_TEXT:
            shot = Path(folder) / f"og-{lang}.png"
            screenshot(og_page(svg, lang, book), shot, 1200, 630)
            Image.open(shot).convert("RGB").save(OG / f"og-{lang}.png", optimize=True)
    print(f"Tayyor: {variant.upper()} variant — static/icons/ va static/og/ yangilandi.")


def preview():
    """Uç variant: katta, ōrta, kiçik (favicon) ōlçamda, yoruḡ va tungi fonda."""
    cells = []
    for variant in VARIANTS:
        data = __import__("base64").b64encode((BRAND / f"logo-{variant}.svg").read_bytes()).decode()
        uri = f"data:image/svg+xml;base64,{data}"
        cells.append(
            f"<div class=card><b>{variant.upper()}</b><div class=row><img src='{uri}' width=160>"
            f"<img src='{uri}' width=64><img src='{uri}' width=32><img src='{uri}' width=16></div>"
            f"<div class='row bar'><img src='{uri}' width=36><span>Yoş dasturçi</span></div>"
            f"<div class='row bar dark'><img src='{uri}' width=36><span>Yoş dasturçi</span></div></div>"
        )
    html = (
        "<!doctype html><meta charset=utf-8><style>body{margin:0;padding:28px;font-family:'Segoe UI',sans-serif;background:#f7f8fc;"
        "display:flex;gap:24px}.card{flex:1;padding:22px;border-radius:18px;background:#fff;box-shadow:0 6px 20px rgba(0,0,0,.08)}"
        "b{font-size:28px;color:#4f46e5}.row{display:flex;align-items:center;gap:22px;margin-top:18px}"
        ".bar{padding:12px 16px;border-radius:12px;border:1px solid #e3e6f0}.bar span{font:800 22px 'Segoe UI';color:#1f2340}"
        ".dark{background:#1b1e2d;border-color:#31354b}.dark span{color:#fff}</style>" + "".join(cells)
    )
    screenshot(html, BRAND / "preview.png", 1380, 470)
    print("static/brand/preview.png tayyor.")


if __name__ == "__main__":
    choice = (sys.argv[1] if len(sys.argv) > 1 else "").lower()
    if choice == "--preview":
        preview()
    elif choice in VARIANTS:
        build(choice)
    else:
        sys.exit(__doc__)
