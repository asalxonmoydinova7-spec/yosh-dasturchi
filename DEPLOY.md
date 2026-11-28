# Saytni doimiy internetga joylaştiriş (Render.com)

Bu yōriqnoma “Yoş dasturçi” saytini GitHub’ga yuklab, **Render.com** bulutli serverida işga tuşirişni qadamma-qadam tuşuntiradi. Oxirida — **Railway** varianti.

## 0. Loyihada nimalar tayyor

| Fayl | Vazifasi |
|---|---|
| `requirements.txt` | Kutubxonalar: Flask, Markdown, python-dotenv va serverda **gunicorn** |
| `gunicorn.conf.py` | Server sozlamalari: `PORT` platformadan olinadi, 1 jarayon × 8 oqim |
| `render.yaml` | Render “Blueprint” — xizmat bir bosişda yaratiladi |
| `Procfile`, `.python-version` | Railway (va boşqa platformalar) uçun |
| `.gitignore` | `.env` (Telegram token), zaxira papkalar va baza GitHub’ga **çiqmaydi** |
| `.env.example` | Barça sozlamalar namunasi |
| `/healthz` | Render sayt tirikligini şu manzil orqali tekşiradi |

Kodda ham tayyorlangan: platforma proksisi ortida haqiqiy foydalanuvçi IP’si va `https` tōḡri aniqlanadi (`TRUST_PROXY=1`), boşqa saytlardan API’ga yuborilgan sōrovlar rad etiladi, baza papkasi avtomatik yaratiladi.

> ⚠️ **Muhim — ma’lumotlar saqlaniş haqida (4-bōlimni albatta ōqing).** Render’ning **bepul** rejasida server diski vaqtinçalik: har yangilanişda va sayt 15 daqiqa “uxlab” qolib, qayta uyḡonganda baza (şarhlar, reytinglar, kōrişlar soni) **boşidan boşlanadi**. Boḡlaniş xabarlari baribir Telegram’ga yetib boradi.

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

Sayt ma’lumotlarni SQLite fayliga yozadi (`data/site.db`). Bepul rejada:

- 🟡 **Render Free** — disk vaqtinçalik: yangilaniş, qayta işga tuşiş yoki 15 daqiqalik “uyqu”dan keyin baza tozalanadi. Uyqudan keyin birinçi oçiliş ~1 daqiqa kutadi. Telegram xabarlari yōqolmaydi (ular darhol botga yuboriladi).
- 🟢 **Doimiy saqlaş (Render, pullik):** xizmatni **Starter** rejasiga ōtkazing va disk ulang:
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
