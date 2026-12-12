"""Qōşimça materiallar: kitoblar, video darslar, ōzbek va xorijiy olimlarning ilmiy işlari.

Ma’lumot: content/materials.json (manbalar 2026-12-12 da tekşirilgan; qayta tekşiriş — tools/check_materials.py).

- /<til>/qoshimcha-materiallar/ — barça materiallar: guruhlar, sinf va til bōyiça saralaş;
- dars oxirida “Çuqurroq ōrganiş” bloki (lessons xaritasi) va sinf sahifasida (grade_levels).

Videolar sayt içida oçiladi: avval faqat muqova rasmi kōrsatiladi, bosilganda youtube-nocookie.com
pleyeri yuklanadi (bosilmaguncha YouTube’ga heç qanday sōrov ketmaydi). Kitob va maqolalar faqat asl
manbaga (naşriyot, muallif sayti yoki DOI) havola qilinadi — fayllar saytda saqlanmaydi.
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "content" / "materials.json"

LANGS = ("uz", "ru", "en")
GRADE_BANDS = ("1-4", "5-9", "10-11")
KINDS = {"video", "playlist", "series", "book", "guide", "article"}
VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")
LIST_ID = re.compile(r"^PL[A-Za-z0-9_-]{16,40}$")
DOI = re.compile(r"^10\.\d{4,9}/\S+$")
NOCOOKIE = "https://www.youtube-nocookie.com/embed/"


class MaterialsError(ValueError):
    pass


def _check(data):
    """Ma’lumot tōḡriligi: xato bōlsa sayt işga tuşmaydi (testlar ham şuni tekşiradi)."""
    groups = {group["id"] for group in data["groups"]}
    seen = set()
    for item in data["items"]:
        ident = item.get("id")
        if not ident or ident in seen:
            raise MaterialsError(f"id takrorlangan yoki bōş: {ident}")
        seen.add(ident)
        if item.get("group") not in groups or item.get("kind") not in KINDS:
            raise MaterialsError(f"{ident}: guruh yoki tur notōḡri")
        if item.get("lang") not in LANGS or not item.get("title"):
            raise MaterialsError(f"{ident}: til yoki sarlavha yōq")
        if any(band not in GRADE_BANDS for band in item.get("grades", [])):
            raise MaterialsError(f"{ident}: sinf oraliḡi notōḡri")
        kind = item["kind"]
        if kind == "video" and not VIDEO_ID.match(item.get("youtube", "")):
            raise MaterialsError(f"{ident}: YouTube video ID notōḡri")
        if kind == "playlist" and not LIST_ID.match(item.get("youtube_list", "")):
            raise MaterialsError(f"{ident}: YouTube pleylist ID notōḡri")
        if item.get("doi") and not DOI.match(item["doi"]):
            raise MaterialsError(f"{ident}: DOI notōḡri")
        if item.get("url") and not item["url"].startswith("https://"):
            raise MaterialsError(f"{ident}: havola https bilan boşlanişi kerak")
        if kind in ("guide", "article") and not (item.get("url") or item.get("doi")):
            raise MaterialsError(f"{ident}: havola yoki DOI yōq")
    for item in data["items"]:
        for episode in item.get("episodes", []):
            if episode not in seen:
                raise MaterialsError(f"{item['id']}: epizod topilmadi: {episode}")
    for key, ids in list(data["lessons"].items()) + list(data["grade_levels"].items()):
        for ident in ids:
            if ident not in seen:
                raise MaterialsError(f"{key}: material topilmadi: {ident}")


def _prepare(item):
    item = dict(item)
    if item["kind"] == "video":
        item["embed"] = f"{NOCOOKIE}{item['youtube']}?autoplay=1&rel=0&modestbranding=1"
        item["thumb"] = f"https://i.ytimg.com/vi/{item['youtube']}/hqdefault.jpg"
        item["link"] = f"https://www.youtube.com/watch?v={item['youtube']}"
    elif item["kind"] == "playlist":
        item["embed"] = f"{NOCOOKIE}videoseries?list={item['youtube_list']}&autoplay=1&rel=0"
        item["link"] = f"https://www.youtube.com/playlist?list={item['youtube_list']}"
    elif item.get("doi"):
        item["link"] = f"https://doi.org/{item['doi']}"
    else:
        item["link"] = item.get("url", "")
    return item


def load(path=SOURCE):
    with Path(path).open(encoding="utf-8") as handle:
        data = json.load(handle)
    _check(data)
    items = {item["id"]: _prepare(item) for item in data["items"]}
    for item in items.values():
        if item["kind"] == "series":
            item["episode_items"] = [items[ident] for ident in item["episodes"]]
            first = item["episode_items"][0]
            item["embed"], item["thumb"], item["link"] = first["embed"], first["thumb"], first["link"]
    return {"groups": data["groups"], "items": items, "lessons": data["lessons"], "grade_levels": data["grade_levels"]}


DATA = load()


def _ordered(items, lang):
    """Joriy tildagi materiallar oldinda, keyin ōzbekça, keyin qolganlari (tartib barqaror)."""
    rank = {lang: 0, "uz": 1}
    return sorted(items, key=lambda item: rank.get(item["lang"], 2))


def page_groups():
    """Sahifa uçun: guruh → kōrinadigan materiallar (seriya epizodlari alohida kōrsatilmaydi)."""
    visible = [item for item in DATA["items"].values() if not item.get("hidden")]
    return [
        {**group, "items": [item for item in visible if item["group"] == group["id"]]}
        for group in DATA["groups"]
    ]


def for_lesson(key, lang, limit=3):
    items = [DATA["items"][ident] for ident in DATA["lessons"].get(key, [])]
    return _ordered(items, lang)[:limit]


def for_grade(level, lang, limit=4):
    items = [DATA["items"][ident] for ident in DATA["grade_levels"].get(level, [])]
    return _ordered(items, lang)[:limit]


def counts():
    visible = [item for item in DATA["items"].values() if not item.get("hidden")]
    videos = sum(len(item.get("episodes", [])) or 1 for item in visible if item["group"] == "video")
    return {
        "videos": videos,
        "books": sum(1 for item in visible if item["group"] == "books"),
        "research": sum(1 for item in visible if item["group"].startswith("research")),
    }
