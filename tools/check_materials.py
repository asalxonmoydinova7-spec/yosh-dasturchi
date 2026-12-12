"""Qōşimça materiallardagi havolalar hali işlayaptimi — tekşiriş.

    python tools/check_materials.py

- YouTube video va pleylistlar: oEmbed orqali (mavjudmi, qaysi kanalniki);
- DOI: doi.org yōnaltiriş beradimi;
- boşqa havolalar: sahifa oçiladimi (ayrim naşriyotlar avtomatik sōrovni 403 bilan rad etadi — ogohlantiriş).
Natija: muammoli manbalar rōyxati; heç biri bōlmasa çiqiş kodi 0.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import materials  # noqa: E402

AGENT = {"User-Agent": "Mozilla/5.0 (link checker)"}


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def _status(url, follow=True):
    opener = urllib.request.build_opener() if follow else urllib.request.build_opener(_NoRedirect)
    try:
        with opener.open(urllib.request.Request(url, headers=AGENT), timeout=25) as reply:
            return reply.status, reply.read(200_000)
    except urllib.error.HTTPError as exc:
        return exc.code, b""
    except OSError as exc:
        return None, str(exc).encode()


def check(item):
    kind = item["kind"]
    if kind == "series":
        return None
    if kind in ("video", "playlist"):
        code, body = _status("https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(item["link"], safe=""))
        if code != 200:
            return f"YouTube topilmadi ({code})"
        author = json.loads(body).get("author_name", "")
        return None if author else "YouTube: kanal nomi yōq"
    if item.get("doi"):
        code, _ = _status("https://doi.org/" + item["doi"], follow=False)
        return None if code in (301, 302, 303, 307, 308) else f"DOI yōnaltirmadi ({code})"
    if item.get("link"):
        code, _ = _status(item["link"])
        if code == 200:
            return None
        return f"ogohlantiriş: avtomatik sōrov rad etildi ({code})" if code in (401, 403, 429) else f"sahifa oçilmadi ({code})"
    return None


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    items = list(materials.DATA["items"].values())
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(check, items))
    problems = [(item, result) for item, result in zip(items, results) if result]
    for item, result in problems:
        print(f"{item['id']:24} {result}  — {item.get('link', '')}")
    errors = [p for p in problems if not p[1].startswith("ogohlantiriş")]
    print(f"\nTekşirildi: {len(items)} ta, muammo: {len(errors)} ta, ogohlantiriş: {len(problems) - len(errors)} ta")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
