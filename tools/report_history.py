"""Loyiha_Hisoboti.docx — 1-bob: shu kungacha bajarilgan ishlar (2026-yil 28-noyabr — 12-dekabr).

Bu matn hujjat birinchi marta yaratilganda bir marta yoziladi. Keyingi ishlar 2-bobga
tools/update_report.py orqali qo‘shib boriladi; bu fayl o‘zgartirilsa, mavjud hujjatga ta’sir qilmaydi.

Bloklar: ("h2", matn) — bo‘lim sarlavhasi, ("p", matn) — xatboshi, ("list", [..]) — ro‘yxat,
("table", [ustunlar], [[qatorlar]]) — jadval, ("note", matn) — kursiv izoh.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 1-bobga kiritilgan commit’lar: avtomatik rejim ularni 2-bobga qayta yozmaydi
RECORDED_COMMITS = (
    "f99583e", "c7da733", "512a8af", "e9aa597", "22fef98", "244907e",
    "c26df53", "682bd83", "e50e132", "a5fdfe8", "777389a", "6afc001",
)

CHRONOLOGY = [
    ("28.11.2026", "f99583e", "Birinchi versiya",
     "Elektron darslik (uz/ru/en), brauzerda Python, C++, JavaScript va Scratch kodini bajarish, "
     "o‘yinlar, testlar, mobil moslashuv, PWA, Render.com/Railway’ga joylashtirish."),
    ("29.11.2026", "c7da733", "Doimiy ma’lumotlar bazasi",
     "PostgreSQL (Neon) va SQLite uchun yagona ma’lumotlar qatlami (db.py)."),
    ("29.11.2026", "512a8af", "Server holatini tekshirish",
     "/healthz manzili baza turi va ulanish holatini ko‘rsatadi (baza ishlamasa — 503)."),
    ("09.12.2026", "e9aa597", "Yakuniy imtihon va sertifikat",
     "Uch darajali imtihon, javoblarni serverda tekshirish, QR-kodli sertifikat, yangi brend."),
    ("09.12.2026", "22fef98", "SITE_URL sozlamasi",
     "Sayt manzili noto‘g‘ri formatda kiritilsa ham to‘g‘ri ajratib olinadi."),
    ("12.12.2026", "244907e", "Imtihonning qat’iy rejimi",
     "Boshqa oynaga o‘tish, skrinshot, chop etish va nusxalash aniqlanadi — urinish to‘xtatiladi."),
    ("12.12.2026", "c26df53", "Autentifikatsiya va xavfsizlik",
     "Telegram va Google OAuth 2.0 orqali parolsiz kirish, CSRF, rate limiting, CSP va boshqa sarlavhalar."),
    ("12.12.2026", "682bd83", "Maxfiylik siyosati",
     "/<til>/maxfiylik/ sahifasi (Google OAuth ilovasini nashr qilish talabi)."),
    ("12.12.2026", "e50e132", "Telegram kirishi mobil qurilmada",
     "Telefon va Telegram ichki brauzerida #tgAuthResult orqali qaytgan natijani qabul qilish."),
    ("12.12.2026", "a5fdfe8", "Majburiy kirish",
     "Sayt faqat Telegram yoki Google orqali kirgandan keyin ochiladi."),
    ("12.12.2026", "777389a", "Natijalarni akkauntda saqlash, SEO",
     "/api/progress, “Davom ettirish” kartasi, robots.txt, sitemap.xml, qidiruv botlarini tekshirish."),
    ("12.12.2026", "6afc001", "Har tashrifda kirish, o‘yin yakuni",
     "Har yangi tashrifda kirish oynasi; o‘yin tugagach keyingi mavzu va keyingi o‘yinga o‘tish."),
]


def _book():
    try:
        with (ROOT / "content" / "book.json").open(encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return {"chapters": []}


def _games():
    sys.path.insert(0, str(ROOT))
    try:
        import games  # noqa: PLC0415

        return games.GAMES
    except Exception:  # noqa: BLE001 — hisobot o‘yinlar ro‘yxatisiz ham yozilsin
        return []
    finally:
        sys.path.pop(0)


def _plain(text):
    """Loyiha matnlaridagi ō, ḡ, ş, ç harflarini standart lotin yozuviga o‘giradi."""
    from update_report import to_standard_latin  # noqa: PLC0415

    return to_standard_latin(text)


def _content_files():
    return sum(1 for _ in (ROOT / "content").rglob("*.md"))


def blocks():
    book = _book()
    chapters = book.get("chapters", [])
    lessons = sum(len(chapter.get("lessons", [])) for chapter in chapters)
    games = _games()

    yield ("h2", "1.1. Loyiha haqida umumiy ma’lumot")
    yield ("p",
           "“Yosh dasturchi” — umumta’lim maktablari o‘quvchilariga dasturlashni o‘rgatish uchun ishlab chiqilgan "
           "interaktiv elektron ta’lim platformasi. Platforma o‘zbek, rus va ingliz tillarida ishlaydi, 1–11-sinflar "
           "uchun bosqichma-bosqich tuzilgan o‘quv mazmunini, brauzerda kod bajarish muhitini, ta’limiy o‘yinlarni, "
           "yakuniy imtihon va sertifikat berish tizimini o‘z ichiga oladi.")
    yield ("p",
           "Ishning maqsadi — o‘quvchida algoritmik tafakkurni shakllantirish, dasturlash tushunchalarini vizual va "
           "o‘yin shaklida tushuntirish hamda o‘qituvchiga o‘zlashtirish natijalarini ob’ektiv baholash vositasini "
           "berishdan iborat. Quyidagi jadvalda loyihada qo‘llangan asosiy texnologiyalar keltirilgan.")
    yield ("table", ["Qatlam", "Texnologiya", "Vazifasi"], [
        ["Server", "Python 3, Flask 3, Jinja2", "Marshrutlar, sahifalar, REST API, autentifikatsiya"],
        ["O‘quv mazmuni", "Markdown, render.py", "Darslar koddan alohida, uch tilda saqlanadi"],
        ["Ma’lumotlar bazasi", "PostgreSQL (Neon), SQLite", "Foydalanuvchilar, sharhlar, imtihon, sertifikatlar"],
        ["Mijoz qismi", "HTML5, CSS3, JavaScript (ES2020)", "Interfeys, o‘yinlar, vidjetlar, sinxronlash"],
        ["Kod bajarish", "Pyodide (WebAssembly), Wandbox API, iframe-sandbox", "Python, C++, JavaScript, Scratch"],
        ["Mobil ilova", "PWA: manifest, service worker", "Telefonga o‘rnatish, internetsiz ishlash"],
        ["Joylashtirish", "Render.com, gunicorn, GitHub", "Avtomatik joylashtirish (autoDeploy)"],
        ["Sinov", "unittest / pytest", "Avtomatlashtirilgan testlar"],
    ])

    yield ("h2", "1.2. Ishlab chiqish bosqichlari xronologiyasi")
    yield ("p",
           "Loyiha Git versiyalarni boshqarish tizimida yuritiladi. Har bir bosqich alohida o‘zgarishlar to‘plami "
           "(commit) sifatida saqlangan. Quyidagi jadval git log tarixi asosida tuzilgan.")
    yield ("table", ["№", "Sana", "Commit", "Bosqich", "Qisqacha mazmuni"],
           [[str(i), date, commit, stage, summary] for i, (date, commit, stage, summary) in enumerate(CHRONOLOGY, 1)])

    yield ("h2", "1.3. Elektron darslik tuzilmasi")
    yield ("p",
           f"Darslik mazmuni content/book.json faylida tavsiflanadi: {len(chapters)} ta bob va {lessons} ta dars. "
           f"Har bir dars matni content/<til>/<bob>/<dars>.md ko‘rinishidagi Markdown faylda saqlanadi "
           f"(jami {_content_files()} ta fayl). Shu tufayli metodist o‘qituvchi dasturlash bilimisiz yangi dars "
           "qo‘sha oladi. Sinflar bo‘yicha yo‘l (1–11-sinflar) content/grades.json faylida berilgan.")
    yield ("table", ["Bob", "Nomi", "Darslar soni"],
           [[str(chapter.get("number") or "—"), _plain(chapter["title"]["uz"]), str(len(chapter.get("lessons", [])))]
            for chapter in chapters])
    yield ("p",
           "render.py moduli Markdown matnni HTML’ga aylantiradi va o‘ziga xos kengaytmalarni qo‘llaydi: bir nechta "
           "tildagi kod tablari (Python, Scratch, C++, JavaScript), :::quiz test bloklari, Mermaid blok-sxemalari, "
           "Scratch bloklari va interaktiv vidjetlar. Natija keshda saqlanadi, sahifalar til prefiksli marshrutlar "
           "orqali beriladi: /uz/kitob/…, /ru/sinflar/…, /en/oyinlar/…")
    yield ("p",
           "Har bir dars yagona tuzilmaga ega: hayotiy misol, nazariya, blok-sxema, “Uch tilda kod” bo‘limi va test. "
           "Dars sahifasida oldingi va keyingi darsga o‘tish, mundarija, o‘qilgan darsni belgilash hamda darsga "
           "bog‘langan o‘yin bannerlari mavjud. Sayt bo‘yicha qidiruv (/<til>/qidiruv/) ikki xil yozuvni teng "
           "tushunadi.")

    yield ("h2", "1.4. Brauzerda kod bajarish muhiti (kod muharriri va kompilyator)")
    yield ("list", [
        "Python — WebAssembly’ga kompilyatsiya qilingan Pyodide interpretatori (static/js/runner.js). Interpretator "
        "birinchi “Ishga tushirish” bosilganda yuklanadi; input() so‘rovlari sahifa ichida beriladi.",
        "JavaScript — asosiy sahifadan to‘liq ajratilgan sandbox iframe ichida bajariladi, cheksiz sikllar "
        "avtomatik to‘xtatiladi.",
        "C++ — Wandbox onlayn kompilyatori orqali, kiritish (cin) ma’lumotlari bilan (static/js/code-runner.js).",
        "Scratch — uch tildagi blok matnini tahlil qiladigan maxsus interpretator; natija kichik sahnada "
        "animatsiya bilan ko‘rsatiladi.",
        "Xatolar o‘quvchiga o‘zbek tilida tushuntiriladi (masalan: “Qavs yoki qo‘shtirnoq yopilmagan”, "
        "“Dastur juda uzoq ishladi — ehtimol, cheksiz sikl”).",
    ])

    yield ("h2", "1.5. Interaktiv vidjetlar va ta’limiy o‘yinlar")
    yield ("p",
           "Abstrakt tushunchalarni ko‘rinadigan jarayonga aylantirish uchun 13 ta vidjet yaratilgan "
           "(static/js/widgets.js): “o‘zgaruvchi qutisi”, “sikl animatori”, “funksiya mashinasi”, “ro‘yxat "
           "vizualizatori” va boshqalar.")
    if games:
        yield ("p",
               f"Geymifikatsiya {len(games)} ta o‘yin orqali amalga oshirilgan (games.py — katalog, "
               "static/js/games.js va games-extra.js — mantiq). Har bir o‘yin darajalardan iborat, natija 1–3 "
               "yulduz bilan baholanadi, keyingi daraja oldingisi bajarilgach ochiladi.")
        yield ("table", ["№", "O‘yin", "Mavzu", "Darajalar"],
               [[str(i), _plain(game["title"]["uz"]), _plain(game["topic"]["uz"]), str(game["levels"])]
                for i, game in enumerate(games, 1)])
    yield ("p",
           "O‘yin oxirgi darajasi tugagach o‘quvchiga “Keyingi mavzu”, “Keyingi o‘yin” va “O‘yinlar ro‘yxati” "
           "tugmalari taklif qilinadi; manzillar serverda til prefiksi bilan hisoblanadi (app.py: next_topic_for, "
           "next_game_for).")

    yield ("h2", "1.6. Ko‘p tillilik")
    yield ("p",
           "Interfeys matnlari i18n.py modulida kalitlar bo‘yicha uch tilda saqlanadi, dars mazmuni esa har bir til "
           "uchun alohida papkada. Tarjimasi hali yo‘q dars asl tilda ko‘rsatiladi va bu haqda ogohlantiriladi. "
           "Til tanlovi cookie’da eslab qolinadi, birinchi tashrifda brauzer tiliga qarab tanlanadi. "
           "Sitemap.xml’da har bir sahifaning uch tildagi muqobillari (hreflang) ko‘rsatilgan.")

    yield ("h2", "1.7. Ma’lumotlar bazasi va jamoaviy funksiyalar")
    yield ("p",
           "db.py moduli ikki rejimda ishlaydi: DATABASE_URL muhit o‘zgaruvchisi berilsa — bulutli PostgreSQL "
           "(Neon, psycopg 3, ulanishlar hovuzi), aks holda — lokal SQLite fayli. SQL so‘rovlarning farqlari "
           "(lastrowid / RETURNING, AUTOINCREMENT / IDENTITY) yagona qatlamda yashirilgan, shuning uchun qolgan "
           "kod ikkala bazada o‘zgarishsiz ishlaydi.")
    yield ("list", [
        "community.py: sharhlar va 1–5 yulduzli reyting (/api/reviews), ko‘rishlar soni (/api/views), "
        "onlayn foydalanuvchilar (/api/presence), statistika (/api/stats).",
        "Aloqa formasi (/api/contact): xabar bazaga yoziladi va Telegram Bot API orqali administratorga "
        "real vaqtda yuboriladi; javoblar foydalanuvchiga qaytariladi (/api/contact/mine).",
        "/healthz — server va baza holatini tekshirish (Render shu manzil orqali saytni kuzatadi).",
    ])

    yield ("h2", "1.8. PWA va moslashuvchan interfeys")
    yield ("p",
           "Platforma Progressive Web App sifatida ishlab chiqilgan: manifest.json va service-worker.js orqali uni "
           "telefon ekraniga ilova sifatida o‘rnatish mumkin. Service worker sahifalar uchun “avval tarmoq” "
           "strategiyasini qo‘llaydi, internet bo‘lmaganda saqlangan nusxa yoki oflayn sahifa ko‘rsatiladi. "
           "Interfeys 320–1920 piksellik ekranlarga moslashtirilgan, yorug‘ va qorong‘i mavzu, shrift o‘lchami "
           "sozlamalari mavjud.")

    yield ("h2", "1.9. Yakuniy imtihon va sertifikat generatsiyasi")
    yield ("p",
           "exam.py moduli uch darajali yakuniy imtihonni amalga oshiradi: boshlang‘ich (1–4-sinf, Scratch, 30 daqiqa), "
           "o‘rta (5–9-sinf, Python, 45 daqiqa) va yuqori (10–11-sinf, C++ va algoritmlar, 50 daqiqa). Savollar "
           "to‘rt turda: test, “kod natijasini top”, “xatoli qatorni top” va amaliy topshiriq (Pyodide’da bajariladi). "
           "O‘tish chegarasi — 70 %.")
    yield ("list", [
        "To‘g‘ri javoblar va amaliy topshiriqlarning kutilgan natijalari brauzerga yuborilmaydi.",
        "Urinish (savollar ro‘yxati va variantlar tartibi) bazada saqlanadi (exam_attempts jadvali), javoblar "
        "faqat serverda tekshiriladi, ball va foiz faqat serverda hisoblanadi.",
        "Har bir urinish faqat bir marta qabul qilinadi, vaqt ham serverda nazorat qilinadi.",
        "Muvaffaqiyatli natija uchun YD-<daraja>-<raqam> ko‘rinishidagi noyob raqamli sertifikat yaratiladi "
        "(certificates jadvali), u QR-kod bilan PNG va PDF ko‘rinishida yuklab olinadi.",
        "Sertifikat haqiqiyligi /sertifikat/<raqam> sahifasida QR-kod orqali tekshiriladi (kirishsiz ham ochiladi).",
    ])

    yield ("h2", "1.10. Imtihon yaxlitligi: qat’iy rejim va nusxalashni bloklash")
    yield ("p",
           "Imtihon paytida o‘quvchining mustaqil ishlashini ta’minlash uchun qat’iy rejim joriy etilgan "
           "(static/js/exam.js, exam.py).")
    yield ("list", [
        "Boshqa varaq, ilova yoki oynaga o‘tish (visibilitychange, blur), sahifani yopish yoki yangilash aniqlanadi.",
        "PrintScreen, Ctrl+P (chop etish) kabi skrinshot va chop etish urinishlari aniqlanadi.",
        "Nusxalash, kesish, joylashtirish, kontekst menyu va sudrab olib tashlash bloklanadi.",
        "Qoida buzilganda server urinishni yopadi (exam_attempts.ended_reason), davom ettirish va javob yuborish "
        "rad etiladi.",
        "Imtihon oldidan qoidalar haqida ogohlantiriladi; imtihon paytida menyu va pastki qism yashiriladi.",
    ])

    yield ("h2", "1.11. Parolsiz autentifikatsiya: Telegram va Google OAuth 2.0")
    yield ("p",
           "auth.py moduli ikki usulda parolsiz kirishni ta’minlaydi. Barcha foydalanuvchilar yagona users jadvalida "
           "saqlanadi: auth_provider, provider_id, full_name, avatar_url (juftlik (auth_provider, provider_id) "
           "noyob).")
    yield ("list", [
        "Telegram (/auth/telegram): Login Widget ma’lumotlari va Telegram WebApp initData qatori qabul qilinadi. "
        "Imzo HMAC-SHA256 bilan tekshiriladi: widget uchun kalit SHA256(bot_token), WebApp uchun "
        "HMAC_SHA256(\"WebAppData\", bot_token). auth_date eskirgan bo‘lsa, ma’lumot rad etiladi.",
        "Mobil qurilmalarda Telegram natijani oauth.telegram.org orqali #tgAuthResult bilan qaytaradi — bu holat "
        "ham qo‘llab-quvvatlanadi.",
        "Google (/auth/google, /auth/google/callback): OAuth 2.0 Authorization Code oqimi, state, nonce va PKCE "
        "(S256) bilan; id_token’da iss, aud, exp va nonce tekshiriladi.",
        "Sessiya imzolangan HttpOnly, SameSite=Lax cookie’da saqlanadi (HTTPS’da Secure). Kirishda sessiya "
        "to‘liq yangilanadi — sessiya fiksatsiyasiga qarshi himoya.",
        "Kirish majburiy: kirmagan foydalanuvchiga faqat ikki usulli kirish sahifasi ko‘rsatiladi, API — 401. "
        "Maxfiylik siyosati, sertifikatni tekshirish, /healthz va PWA fayllari ochiq qoladi.",
        "Har bir yangi tashrifda kirish oynasi qayta chiqadi: brauzer yopilganda yoki LOGIN_IDLE_MINUTES "
        "(standart 30) daqiqa faollik bo‘lmasa sessiya tugaydi.",
        "Imtihon urinishi va sertifikat foydalanuvchi akkauntiga (user_id) bog‘lanadi.",
    ])

    yield ("h2", "1.12. Sayt xavfsizligi tizimi")
    yield ("p", "security.py moduli barcha so‘rovlar uchun quyidagi himoya choralarini qo‘llaydi.")
    yield ("table", ["Tahdid", "Himoya chorasi", "Amalga oshirilishi"], [
        ["CSRF", "Sinxronlangan token",
         "Har sessiyada tasodifiy token; har bir POST so‘rovda X-CSRF-Token sarlavhasi talab qilinadi"],
        ["Brute-force, spam, DoS", "Rate limiting",
         "IP bo‘yicha sirpanuvchi oyna: /auth/* — 15, sharh/xabar — 10, imtihon — 30 so‘rov/daqiqa (429 javob)"],
        ["XSS", "Kirishda tozalash, chiqishda ekranlash",
         "HTML teglar va boshqaruv belgilari olib tashlanadi; Jinja avtomatik ekranlaydi; JS faqat textContent"],
        ["SQL Injection", "Parametrlangan so‘rovlar", "Barcha SQL so‘rovlar “?” parametrlari bilan yozilgan"],
        ["Clickjacking", "X-Frame-Options: DENY", "frame-ancestors 'none' (CSP) bilan birga"],
        ["MIME sniffing", "X-Content-Type-Options: nosniff", "Barcha javoblarda"],
        ["Skript in’eksiyasi", "Content-Security-Policy",
         "Har so‘rovda yangi nonce, ruxsat etilgan CDN manbalari ro‘yxati, object-src 'none'"],
        ["Ochiq yo‘naltirish", "safe_next()", "Faqat shu saytdagi nisbiy manzillarga qaytarish"],
        ["Imtihon natijasini soxtalashtirish", "Server tomonida baholash",
         "Ball va sertifikat faqat backendda hisoblanadi, brauzerdan kelgan “ball” e’tiborsiz qoladi"],
    ])
    yield ("p",
           "Qo‘shimcha ravishda Referrer-Policy, Permissions-Policy, Cross-Origin-Opener-Policy va HTTPS’da "
           "Strict-Transport-Security sarlavhalari beriladi; foydalanuvchi avatarlari faqat Telegram va Google "
           "xostlaridan qabul qilinadi.")

    yield ("h2", "1.13. O‘quv natijalarini akkauntda saqlash va qidiruv tizimlarida ko‘rinish")
    yield ("list", [
        "progress.py (/api/progress): tugatilgan darslar, o‘yin yulduzlari, sozlamalar va oxirgi ochilgan sahifa "
        "foydalanuvchi akkauntida saqlanadi va istalgan qurilmada tiklanadi (static/js/sync.js).",
        "Qayta kirishda qurilmadagi yuborilmay qolgan natijalar serverdagilar bilan birlashtiriladi — ma’lumot "
        "yo‘qolmaydi. Chiqishda shaxsiy natijalar qurilmadan tozalanadi.",
        "Bosh sahifadagi “Davom ettirish” kartasi o‘quvchini oxirgi sahifa va joyiga qaytaradi.",
        "SEO: robots.txt, uch tilli sitemap.xml (hreflang); DNS orqali tekshirilgan Google, Bing va Yandex "
        "botlari sahifa mazmunini ko‘radi, sahifalarda isAccessibleForFree: false belgisi qo‘yilgan.",
    ])

    yield ("h2", "1.14. Sinov va joylashtirish")
    yield ("p",
           "Tizim sifati avtomatlashtirilgan testlar bilan nazorat qilinadi (tests/test_app.py, "
           "tests/test_security.py): sahifalar, imtihon, sertifikat, Telegram va Google imzolarini tekshirish, "
           "CSRF, rate limiting, majburiy kirish va natijalarni saqlash. Testlar SQLite va PostgreSQL rejimlarida "
           "ishlaydi; joriy holatda 99 ta test muvaffaqiyatli o‘tadi.")
    yield ("p",
           "Sayt Render.com bulutli serverida gunicorn orqali ishlaydi (render.yaml), GitHub’ga yuborilgan har bir "
           "o‘zgarish avtomatik joylashtiriladi. Doimiy ma’lumotlar Neon PostgreSQL bazasida saqlanadi. Maxfiy "
           "sozlamalar (TELEGRAM_BOT_TOKEN, GOOGLE_CLIENT_SECRET, SECRET_KEY) .env faylida yoki server panelida "
           "saqlanadi va Git’ga chiqmaydi. Joylashtirish yo‘riqnomasi — DEPLOY.md.")
    yield ("note",
           "1-bob 2026-yil 12-dekabr holatiga ko‘ra git log tarixi va loyiha fayllari tahlili asosida tuzilgan. "
           "Keyingi ishlar 2-bobga xronologik tartibda qo‘shib boriladi.")
