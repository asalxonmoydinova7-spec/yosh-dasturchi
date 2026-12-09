# Yoş dasturçi — interaktiv elektron ōquv qōllanma

**Mavzu:** Maktab ōquvçilari uçun dasturlaşni ōrgatuvçi elektron ōquv qōllanma yaratiş.

d2l.ai uslubidagi uç tilli (ōzbek, rus, ingliz) veb-qōllanma: raqamlangan boblar, çapda mundarija, ōngda “Uşbu sahifada” navigatsiyasi. Har bir darsda tuşuntiriş, 4 tilda kod (Python / Scratch / C++ / JavaScript), brauzerda işlaydigan Python, interaktiv animatsiya, test va mavzuga mos ōyin bor. Alohida bōlimda 1–11-sinflar uçun ōquv yōli berilgan.

## Işga tuşiriş

```powershell
pip install -r requirements.txt
python app.py
```

Sōng brauzerda `http://127.0.0.1:5000` ni oçing (avtomatik ravişda `/uz/` ga ōtadi). Windows’da `start.bat` ni ikki marta bosiş kifoya.

Testlar: `python -m unittest discover -s tests`

- **Telefondan (şu Wi-Fi’da):** server konsolida kōrsatilgan `http://192.168.…:5000/` manzilni oçing.
- **Vaqtinçalik ommaviy HTTPS havola:** `start-public.bat` (Cloudflare Tunnel, akkauntsiz).
- **Doimiy internetga joylaştiriş (Render.com / Railway):** [DEPLOY.md](DEPLOY.md).

## Imkoniyatlar

| Bōlim | Tavsif |
|---|---|
| 🌐 3 til | `/uz/`, `/ru/`, `/en/` — interfeys, darslar, animatsiyalar, ōyinlar va sinflar tōliq tarjima qilingan; til tanlagiç ōşa sahifada qoladi, tanlov eslab qolinadi |
| 📖 Kitob | 10 bob, 25 dars, avtomatik raqamlaş (2.1, 2.1.1), oldingi/keyingi dars, Mermaid blok-sxemalar |
| 🎓 Sinflar (1–11) | Har bir sinf uçun: yoşi, mavzular, kod misollari, animatsiyalar, tavsiya etilgan darslar va ōyinlar |
| 🎬 13 animatsiya | Algoritm tartibi, blok-sxema, ōzgaruvçi qutilari, type(), amallar, taqqoslaş tarozisi, if/elif, for, while (raketa), rōyxat, funksiya maşinasi, toşbaqa, “Sonni top” |
| 🎮 13 ōyin | Har bir bobning ōz ōyini + qiziqarli ōyinlar (pastdagi jadval) |
| ▶️ Brauzerda Python | Pyodide; `input()` işlaydi, çeksiz sikl 5 soniyada tōxtatiladi, xatolar 3 tilda tuşuntiriladi |
| ✦ Testlar, 🔍 qidiruv, ✓ progress, 🌙 tungi rejim, 🖨 çop etiş | |
| Aa Kōriniş sozlamalari | Header’dagi **Aa** tugmasi: matn ōlçami (A− / A+ / Asl holat), orqa fon va aksent rangi (`<input type="color">` + tayyor ranglar). `localStorage` (`yd-look`) da saqlanadi |
| 👁 Statistika | Har bir darsning kōrişlar soni (dars sarlavhasi ostida) va hozir saytdagi foydalanuvçilar soni (footer). SQLite’da saqlanadi |
| 💬 Fikr-mulohazalar | Har bir dars ostida va `/<til>/fikrlar/` sahifasida: 1–5 yulduz, maqtov/taklif/kamçilik, barça şarhlar rōyxati va ōrtaça baho |
| ✉️ Boḡlaniş | Header/footer’dagi ✉️ tugmasi — “Boḡlaniş va qōşimça xizmatlar” oynasi. Xabarlar va yangi şarhlar Telegram bot orqali adminga yuboriladi |

### Telegram bot va ma’lumotlar bazasi

1. [@BotFather](https://t.me/BotFather) da bot yarating va tokenni oling; botga `/start` yozing.
2. Ōz chat ID’ingizni bilib oling (masalan, @userinfobot).
3. `.env.example` ni `.env` ga nusxalab, `TELEGRAM_BOT_TOKEN` va `TELEGRAM_ADMIN_ID` ni yozing (`python-dotenv` orqali ōqiladi; `.env` `.gitignore`da).

Token bōlmasa ham sayt işlaydi — xabar va şarhlar faqat bazaga yoziladi. Barça ma’lumotlar `data/site.db` (SQLite) da: `views`, `presence`, `reviews`, `messages` jadvallari. Nomaqbul şarhni yaşiriş: `UPDATE reviews SET hidden = 1 WHERE id = …;`

API: `POST /api/presence`, `POST /api/views`, `GET /api/stats`, `GET|POST /api/reviews`, `POST /api/contact`. Spamdan himoya: yaşirin maydon va bitta IP’dan 20 soniyada bir marta yuboriş (`config.py`).

### 🏅 Yakuniy imtihon va sertifikat

`/<til>/imtihon/` — uç daraja, har biriga alohida sertifikat:

| Daraja | Savollar | Vaqt | Tarkib |
|---|---|---|---|
| 🟢 Boşlanḡiç (1–4-sinf, Scratch) | 25 | 30 daqiqa | 18 test, 4 “kod natijasini top”, 3 “xatoli qatorni top” |
| 🔵 Ōrta (5–9-sinf, Python) | 30 | 45 daqiqa | 18 test, 6 natija, 4 xatoli qator, 2 amaliy topşiriq |
| 🟣 Yuqori (10–11-sinf, C++ va algoritmlar) | 30 | 50 daqiqa | 16 test, 7 natija, 5 xatoli qator, 2 amaliy topşiriq |

- Testlar darslar va sinf sahifalaridagi `:::quiz` bloklaridan (faqat darajaga mos bōlimlardan, `exam.py` → `LEVELS`) olinadi; yangi turlar — `content/exam/questions.json`. Savollar va variantlar har safar aralaştiriladi.
- Amaliy topşiriq brauzerda (Pyodide) bajariladi; serverga faqat dastur natijalari yuboriladi va kutilgan natija bilan soliştiriladi (2 ball; testlarning yarmi ōtsa — 1 ball).
- Ōtiş çegarasi 70%. Yiqilsa — xato qilingan mavzular rōyxati va dars/sinf bōlimiga havolalar.
- Tōḡri javoblar brauzerga yuborilmaydi, tekşiruv serverda; uriniş bazada saqlanadi, faqat bir marta qabul qilinadi, vaqt serverda nazorat qilinadi.
- Sertifikat: ism, daraja, ball, sana, noyob raqam (`YD-O-7K3M9XQ2`) va QR-kod. PNG yoki PDF sifatida yuklab olinadi. Tekşiriş: `/sertifikat/<raqam>` (QR-kod şu manzilga olib boradi). Jadvallar: `exam_attempts`, `certificates`.
- QR-kod va havola rasmi uçun bulutli serverda `SITE_URL` ni (masalan, `https://yosh-dasturchi.onrender.com`) kiriting.
- ⚠️ Saytda login yōq: sertifikat “şu ismli şaxs testdan ōtdi” degani, şaxsni tasdiqlamaydi.

### 🎨 Logotip va havola rasmi

Uç variant: `static/brand/logo-a.svg`, `logo-b.svg`, `logo-c.svg` (taqqoslaş: `static/brand/preview.png`). Tanlangan variant hamma joyga (sarlavha, favicon, telefon ilovasi ikonalari, sertifikat, Telegram/Facebook’dagi havola rasmi `static/og/og-<til>.png`) bitta buyruq bilan qōyiladi:

```powershell
python tools/brand.py a        # yoki b, c  (Google Chrome kerak)
python tools/brand.py --preview
```

### Ōyinlar

| Bob | Ōyinlar |
|---|---|
| 1. Algoritmlar | 🤖 Robot yōli, 🧱 Kodni yiḡ (qatorlarni tartiblaş) |
| 2. Ōzgaruvçilar | 🧺 Turlarni tut, 🃏 Xotira kartalari, 🔍 Kod natijasini top |
| 3. Şartlar | 🚦 Şart darvozasi |
| 4. Sikllar | 🔁 Sikl ustasi (range) |
| 5. Rōyxatlar | 🎯 Indeks ovçisi |
| 6. Funksiyalar | ⚙️ Funksiyani top |
| 7. Grafika | 🐢 Toşbaqa rassom |
| 8. Loyihalar | 🐞 Xato ovçisi |
| 10. Luḡatlar va tōplamlar | 🔑 Luḡat kaliti |
| Qiziqarli | ✏️ Krossvord (avtomatik yiḡiladi, 3 tilda), 🔤 Sōz qidiriş |

## Tuzilma

```
bmi/
├── app.py              # Flask: til prefiksli marşrutlar, kitob, sinflar, qidiruv
├── i18n.py             # Interfeys matnlari (uz / ru / en)
├── render.py           # Markdown → HTML (tablar, testlar, vidjetlar, raqamlaş)
├── games.py            # Ōyinlar katalogi (3 tilda)
├── community.py        # Kōrişlar, onlayn, şarhlar, boḡlaniş (SQLite) + Telegram bot
├── config.py           # BOT_TOKEN, ADMIN_CHAT_ID, baza yōli (.env dan ham ōqiydi)
├── content/
│   ├── book.json       # Boblar va darslar (sarlavhalar 3 tilda)
│   ├── grades.json     # 1–11-sinflar ma’lumotlari
│   ├── uz/ ru/ en/     # Har bir til: <bob>/<dars>.md va sinflar/<n>.md
├── templates/          # base, home, book, chapter, lesson, grades, grade, games, game, search, 404
├── static/css/         # main, widgets, games, extra
├── static/js/          # app, widgets, runner, games, games-extra
└── tests/test_app.py   # 26 ta test (har bir sahifa × 3 til)
```

## Yangi dars qōşiş

1. `content/book.json` dagi kerakli bobga `{"slug": "yangi-dars", "game": "trace", "title": {"uz": "…", "ru": "…", "en": "…"}}` qōşing.
2. `content/uz/<bob-id>/yangi-dars.md` faylini yarating (ru va en versiyalari ixtiyoriy — bōlmasa, ōzbekça matn ogohlantiriş bilan kōrsatiladi).

Markdown kengaytmalari:

````markdown
:::tabs
```python-run
print("Brauzerda işlaydi")
```
```scratch
event: ▶ bosilganda
looks: `Salom` de
```
:::

::: widget loop-animator

:::note Sarlavha
Eslatma matni (şuningdek :::tip va :::warning)
:::

```mermaid
flowchart TD
    A(["Boşlaş"]) --> B{"şart?"}
```

:::quiz
? Savol matni
- notōḡri variant
+ tōḡri variant
> Izoh
:::
````

Natijalar (progress va yulduzlar) hamda kōriniş sozlamalari faqat ōquvçining brauzerida (`localStorage`) saqlanadi. Serverga faqat anonim statistika (dars kōrişlari, tasodifiy sessiya ID’si) hamda foydalanuvçi ōzi yuborgan şarh va xabarlar boradi.
