# Saytni doimiy internetga joylaştiriş (Render.com)

Bu yōriqnoma “Yoş dasturçi” saytini GitHub’ga yuklab, **Render.com** bulutli serverida işga tuşirişni qadamma-qadam tuşuntiradi. Oxirida — **Railway** varianti.

## 0. Loyihada nimalar tayyor

| Fayl | Vazifasi |
|---|---|
| `requirements.txt` | Kutubxonalar: Flask, Markdown, python-dotenv, **psycopg** (PostgreSQL) va serverda **gunicorn** |
| `db.py` | Baza: `DATABASE_URL` bōlsa — PostgreSQL (Neon), bōlmasa — lokal SQLite |
| `gunicorn.conf.py` | Server sozlamalari: `PORT` platformadan olinadi, 1 jarayon × 8 oqim |
| `render.yaml` | Render “Blueprint” — xizmat bir bosişda yaratiladi |
| `Procfile`, `.python-version` | Railway (va boşqa platformalar) uçun |
| `.gitignore` | `.env` (Telegram token), zaxira papkalar va baza GitHub’ga **çiqmaydi** |
| `.env.example` | Barça sozlamalar namunasi |
| `/healthz` | Render sayt tirikligini şu manzil orqali tekşiradi |

Kodda ham tayyorlangan: platforma proksisi ortida haqiqiy foydalanuvçi IP’si va `https` tōḡri aniqlanadi (`TRUST_PROXY=1`), boşqa saytlardan API’ga yuborilgan sōrovlar rad etiladi, baza papkasi avtomatik yaratiladi.

> ⚠️ **Muhim — ma’lumotlar saqlaniş haqida (4-bōlim).** Render’ning **bepul** rejasida server diski vaqtinçalik. Şarhlar, reytinglar va kōrişlar soni ōçib ketmasligi uçun bepul **Neon PostgreSQL** bazasini ulang — `DATABASE_URL` (1 daqiqalik iş).

---

## 1. Git’ni ōrnatiş (bir marta)

Kompyuteringizda Git hali yōq. PowerShell’da:

```powershell
winget install --id Git.Git -e
```

Ōrnatilgandan keyin PowerShell’ni **yopib, qayta oçing** va ōzingizni tanitib qōying (GitHub’dagi ism va email):

```powershell
git config --global user.name "Ismingiz"
git config --global user.email "sizning@email.com"
```

## 2. Loyihani GitHub’ga yuklaş

1. <https://github.com> da akkaunt oçing (bōlmasa).
2. Ōng yuqoridagi **+** → **New repository**:
   - Repository name: `yosh-dasturchi`
   - **Private** ni tanlang (tavsiya etiladi)
   - “Add a README” va boşqa belgilarni **qōymang** (loyihada bor)
   - **Create repository** ni bosing.
3. PowerShell’da loyiha papkasida:

```powershell
cd C:\Users\Lenovo\Desktop\bmi
git init -b main
git add .
git status
```

4. **Tekşiring:** `git status` rōyxatida `.env`, `.backup-yangi-alifbo`, `.backup-sinflar` va `data/site.db` **bōlmasligi kerak**. Ular bōlsa — tōxtang va `.gitignore` faylini tekşiring.
5. Saqlaş va yuklaş (`SIZNING-LOGIN` ōrniga GitHub loginingiz):

```powershell
git commit -m "Yoş dasturçi: birinçi versiya"
git remote add origin https://github.com/SIZNING-LOGIN/yosh-dasturchi.git
git push -u origin main
```

Birinçi `push` da brauzer oynasi oçilib, GitHub’ga kiriş sōraladi — ruxsat bering.

## 3. Render.com da işga tuşiriş

1. <https://render.com> → **Get Started** → **GitHub orqali kiriş**. Render’ga `yosh-dasturchi` repozitoriyasiga ruxsat bering.
2. **New +** → **Blueprint** → `yosh-dasturchi` ni tanlang → **Connect**.
   Render `render.yaml` ni ōqib, “yosh-dasturchi” xizmatini kōrsatadi.
3. Sōralgan ikki qiymatni kiriting (ular `.env` faylingizda bor):
   - `TELEGRAM_BOT_TOKEN` — bot tokeni
   - `TELEGRAM_ADMIN_ID` — xabarlar boradigan çat ID’si
   - `SITE_URL` — saytning manzili (5-qadamdagi, masalan `https://yosh-dasturchi.onrender.com`): sertifikatdagi QR-kod va Telegram/Facebook’dagi havola rasmi şu manzil bilan yoziladi. Hozirça bilmasangiz, keyin **Environment** bōlimida qōşing
4. **Apply** ni bosing. Birinçi yiḡiş (build) 2–5 daqiqa davom etadi. Jurnalda `Booting worker` va `Your service is live 🎉` çiqişi kerak.
5. Sayt manzili: `https://yosh-dasturchi.onrender.com` (nom band bōlsa, Render oxiriga harf-raqam qōşadi).

<details>
<summary>Blueprint’siz, qōlda yaratiş</summary>

**New +** → **Web Service** → repozitoriyni tanlang va kiriting:

| Maydon | Qiymat |
|---|---|
| Runtime | Python 3 |
| Region | Frankfurt |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn -c gunicorn.conf.py app:app` |
| Instance Type | Free |
| Health Check Path | `/healthz` (Advanced bōlimida) |

**Environment** bōlimida: `PYTHON_VERSION` = `3.13.5`, `TRUST_PROXY` = `1`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_ADMIN_ID`.
</details>

### Tekşiriş

- `https://…onrender.com/healthz` → `{"ok": true}`
- Boş sahifa, darslar, ōyinlar oçiladi; Python/C++/JS/Scratch kodlari işlaydi.
- Pastdagi **✉️ Boḡlaniş** orqali sinov xabari yuboring — Telegram botingizga kelişi kerak.
- Telefonda saytni oçing: endi HTTPS bōlgani uçun **📲 Ilovani ōrnatiş** (Android) va “Asosiy ekranga” (iPhone) tōliq işlaydi.

## 4. Ma’lumotlar (şarhlar, reytinglar, kōrişlar) saqlanişi

Sayt bazani quyidagiça tanlaydi (`db.py`):

- `DATABASE_URL` **bor** → taşqi **PostgreSQL** (masalan, Neon). Ma’lumotlar server qayta işga tuşganda ham saqlanadi.
- `DATABASE_URL` **yōq** → lokal SQLite fayli `data/site.db` (kompyuterda — avvalgidek).

Render Free’da disk vaqtinçalik, şuning uçun u yerda **albatta `DATABASE_URL` qōying**. Jadvallar birinçi ulanişda avtomatik yaratiladi.

> Ōquvçining natijalari (ōzlaştirilgan darslar, yulduzlar, şrift/rang sozlamalari) serverda emas, foydalanuvçining ōz brauzerida saqlanadi — ular server qayta işga tuşganda ōçmaydi.

### 4.1. Neon’dan bepul `DATABASE_URL` oliş (1 daqiqa)

1. <https://neon.tech> → **Sign up** → **Continue with GitHub**.
2. Yangi loyiha: **Project name** `yosh-dasturchi`, **Postgres version** — taklif qilingani, **Region** — **AWS US West 2 (Oregon)** (Render xizmatingiz Oregon’da; Frankfurt’da bōlsa — **AWS Europe Central 1 (Frankfurt)**). **Create project**.
3. Oçilgan **Connect to your database** oynasida:
   - **Connection pooling** yoqilgan bōlsin (manzilda `-pooler` sōzi bōladi);
   - pastdagi havolani **Copy** qiling. U şunday kōrinişda: `postgresql://neondb_owner:…@ep-…-pooler.us-west-2.aws.neon.tech/neondb?sslmode=require`
4. Bu havola — parol. Uni heç kimga yubormang va GitHub’ga qōymang.

### 4.2. Render’ga qōşiş

1. <https://dashboard.render.com> → **yosh-dasturchi** xizmati → çapdagi **Environment**.
2. **Add Environment Variable**: Key = `DATABASE_URL`, Value = Neon’dan nusxalangan havola.
3. **Save Changes** → Render saytni qayta işga tuşiradi (1–2 daqiqa).
4. Tekşiriş: saytda biror darsga şarh qoldiring, keyin Render’da **Manual Deploy → Restart service** qiling — şarh joyida qolişi kerak.

### 4.3. Boşqa variantlar

- 🟢 **Render pullik disk:** xizmatni **Starter** rejasiga ōtkazing va disk ulang:
  1. Render → xizmat → **Disks** → **Add Disk**: Mount Path `/var/data`, hajm 1 GB.
  2. **Environment** → `YD_DATABASE` = `/var/data/site.db` qōşing.
  3. Yoki `render.yaml` dagi `disk:` va `YD_DATABASE` qatorlaridan `#` belgisini olib, `plan: starter` qiling va `git push` qiling.
- Boşqa yōl — **Railway** (5-bōlim): Volume (doimiy disk) bilan.

Kompyuterdagi `data/site.db` GitHub’ga yuklanmaydi — serverda baza bōş holda boşlanadi va avtomatik yaratiladi.

## 5. Railway varianti (doimiy disk bilan)

1. <https://railway.com> → GitHub orqali kiriş → **New Project** → **Deploy from GitHub repo** → `yosh-dasturchi`.
   Railway `Procfile` va `.python-version` ni ōzi taniydi.
2. Xizmat → **Variables**: `TRUST_PROXY` = `1`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_ADMIN_ID`, `YD_DATABASE` = `/data/site.db`.
3. Xizmat ustida ōng tugma → **Attach Volume** → Mount path: `/data`.
4. **Settings** → **Networking** → **Generate Domain** — `https://….up.railway.app` manzil beriladi.
5. **Settings** → **Deploy** → Healthcheck Path: `/healthz`.

Railway bepul sinov kreditidan keyin oyiga ~5$ (Hobby) tōlovni talab qiladi.

## 6. Saytni yangilaş

Kodni ōzgartirgandan keyin:

```powershell
git add .
git commit -m "Nima ōzgarganini qisqa yozing"
git push
```

Render (va Railway) yangi versiyani avtomatik yiḡib, 2–3 daqiqada saytga çiqaradi.

## 7. Muammolar va yeçimlar

| Belgi | Sabab va yeçim |
|---|---|
| Build `Python version` xatosi | Environment’da `PYTHON_VERSION` = `3.13.5` borligini tekşiring |
| Sayt 1 daqiqa oçilmaydi, keyin oçiladi | Bepul reja “uyqu”dan uyḡonmoqda — normal holat |
| `502 Bad Gateway` | Logs’da xatoni qarang; Start Command `gunicorn -c gunicorn.conf.py app:app` ekanini tekşiring |
| Telegram’ga xabar kelmaydi | `TELEGRAM_BOT_TOKEN` va `TELEGRAM_ADMIN_ID` tōḡri kiritilganini, botga oldin `/start` yozganingizni tekşiring |
| Şarhlar yōqolib qolyapti | Bepul reja diski vaqtinçalik — 4-bōlim |
| “Juda tez yuboryapsiz” (429) hammaga çiqyapti | `TRUST_PROXY` = `1` qōyilmagan |
| `git status` da `.env` kōrinyapti | **push qilmang!** `.gitignore` faylini tekşiring. Agar token GitHub’ga çiqib ketgan bōlsa — @BotFather’da `/revoke` bilan yangi token oling |

## 8. Ōz domeningiz (ixtiyoriy)

Render → xizmat → **Settings** → **Custom Domains** → domeningizni qōşing va domen panelida Render kōrsatgan CNAME yozuvini kiriting. HTTPS sertifikati avtomatik beriladi.

## Ixtiyoriy kiriş (Telegram / Google) va xavfsizlik

Saytni kirmasdan ham ōqiş mumkin. Yuqori paneldagi “🔑 Kiriş” tugmasi faqat kamida bitta usul sozlanganda kōrinadi.

1. **SECRET_KEY** — Render’da `render.yaml` uni avtomatik yaratadi. Boşqa joyda: `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
2. **Telegram** — `TELEGRAM_BOT_TOKEN` yetarli. @BotFather → `/setdomain` → sayt domeni (masalan, `yosh-dasturchi.onrender.com`).
   Domen ulanmasa, Telegram oynasi “Bot domain invalid” deydi.
3. **Google** — console.cloud.google.com → APIs & Services → Credentials → *OAuth client ID* (Web application).
   *Authorized redirect URI*: `https://<sayt>/auth/google/callback`. `GOOGLE_CLIENT_ID` va `GOOGLE_CLIENT_SECRET` ni kiriting.
4. HTTPS’da `SITE_URL` ni https bilan kiriting — sessiya cookie’si avtomatik `Secure` bōladi.

Himoya: barça POST sōrovlarda CSRF token, kiriş/şarh/imtihon uçun IP bōyiça daqiqalik limit
(`RATE_LIMIT_AUTH=15`, `RATE_LIMIT_COMMENTS=10`, `RATE_LIMIT_EXAM=30`), CSP va boşqa xavfsizlik sarlavhalari,
foydalanuvçi matnidan HTML teglarni olib taşlaş. Imtihon balli va sertifikat faqat serverda hisoblanadi.

## Admin paneli (/admin/)

Panel alohida login va parol bilan oçiladi (Telegram/Google kirişidan mustaqil). Sozlaş:

1. Kompyuterda: `python tools/admin_password.py` — login va parolni sōraydi (parol ekranda kōrinmaydi),
   `ADMIN_USERNAME=...` va `ADMIN_PASSWORD_HASH=...` qatorlarini çiqaradi. Parolning ōzi heç qayerga yozilmaydi.
2. Render → Service → **Environment** → şu ikki qiymatni kiriting → *Save changes* (sayt qayta işga tuşadi).
3. `https://<sayt>/admin/` — login va parol bilan kiring.

Panelda: foydalanuvçilar soni, ism-familiyasi, Telegram @username, kiriş-çiqiş tarixi, onlayn foydalanuvçilar;
fikrlarni yaşiriş/ōçiriş, xabarlar, sertifikatlar va imtihon urinişlarini ōçiriş; foydalanuvçini bloklaş,
natijasini tozalaş yoki akkauntini ōçiriş; CSV eksport; adminning barça amallari jurnali.
Qiymatlar kiritilmagan bōlsa, `/admin/` 404 qaytaradi. Parolni almaştirsangiz, eski admin sessiyalari bekor bōladi.

## Sinov (beta) rejimi: sōrovnoma va manbalar

- Sayt tepasida “🧪 Sinov rejimi” çizigi kōrinadi va `/uz/sorovnoma/` sahifasiga olib boradi. Foydalanuvçi uni yopsa,
  7 kundan keyin yana kōrinadi. Rasmiy işga tuşirganda Render → Environment → `BETA_MODE=0`.
- Sōrovnoma javoblari: admin panel → **Sōrovnoma** (xulosa, izohlar, CSV). Har bir yangi javob haqida Telegram’ga xabar keladi.
- Qayerdan kelişgani: admin panel → **Manbalar** → nom yozing (masalan `maktab5`) → tayyor havolani nusxalab,
  faqat şu joyga tarqating: `https://<sayt>/uz/?from=maktab5`. Panelda taşriflar, yangi akkauntlar va konversiya kōrinadi.

## Telegram orqali kiriş — bot orqali (telefon raqamsiz)

“Telegram orqali kiriş” bosilganda botimiz oçiladi: foydalanuvçi “Start” va “✅ Ha, kiraman” tugmalarini bosadi,
sayt ōzi kiradi (Telegram’ning “Login request” xabari va telefon raqam sōralmaydi). Qōşimça sozlama kerak emas:
birinçi kiriş urinişida sayt botga webhook’ni ōzi ulaydi (`<SITE_URL>/auth/telegram/webhook`, faqat HTTPS).
Muhim: şu bot boşqa joyda webhook yoki getUpdates bilan işlatilmasin — Telegram yangiliklarni faqat bitta joyga yuboradi.
Eski usul (telefon raqam orqali) kutiş oynasidagi havola orqali qoladi. Ōçiriş: `TELEGRAM_BOT_LOGIN=0`.
