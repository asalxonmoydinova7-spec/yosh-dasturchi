# CLAUDE.md — “Yosh dasturchi” loyihasi

## Majburiy qoida: Loyiha_Hisoboti.docx ni davom ettirish

Har safar foydalanuvchi topshirig‘i bilan loyihaga yangi funksiya qo‘shilganda, xato tuzatilganda yoki
o‘zgartirish kiritilganda, ish yakunida albatta `python tools/update_report.py` skriptini ishga tushirib,
yangi bajarilgan ishni `Loyiha_Hisoboti.docx` faylining oxiridan davom ettirib yozib bor.

Qanday yoziladi:

```
python tools/update_report.py --title "Bosqich / funksiya nomi" \
  --text "Nima qilindi (1–2 gap)." \
  --text "Qanday ishlaydi: texnik tafsilotlar, marshrutlar, jadvallar, xavfsizlik jihatlari." \
  --text "- ro‘yxat bandi" --text "- yana bir band" \
  [--files "app.py, auth.py"] [--commit HEAD]
```

- Matn o‘zbek tilida, standart lotin yozuvida (o‘, g‘, sh, ch — ō, ḡ, ş, ç emas), BMI uchun mos
  ilmiy-texnik uslubda yoziladi.
- `--files` berilmasa: `--commit` bo‘lsa shu commit fayllari, aks holda git’dagi saqlanmagan o‘zgarishlar olinadi.
- Commit qilingan ish uchun `--commit HEAD` qo‘shing — shunda u `--from-git` rejimida qayta yozilmaydi.
- Skript faqat to‘ldiradi (append): eski yozuvlar hech qachon o‘chirilmaydi. Hujjatni qo‘lda qayta
  yaratmang va `Loyiha_Hisoboti.docx` ni o‘chirmang.
- Hujjat Word’da ochiq bo‘lsa, skript yozolmaydi — foydalanuvchidan faylni yopishni so‘rang.
- Yozuv qo‘shilmay qolgan commit’lar bo‘lsa: `python tools/update_report.py --from-git`.

## Majburiy qoida: har bir o‘zgarishni saqlash (commit + joylash)

Har bir o‘zgartirish yoki yangi funksiya tugagach, foydalanuvchidan qayta so‘ramasdan quyidagi tartibda saqlanadi:

1. `python -m pytest -q tests` — testlar o‘tishi shart (o‘tmasa: avval tuzatiladi, push qilinmaydi).
2. `python tools/update_report.py ...` — Loyiha_Hisoboti.docx ga yozuv (yuqoridagi qoida).
3. `git add <faqat shu ishga tegishli fayllar>` → `git commit` → `git push origin main`.
   Render `main` ni avtomatik joylaydi; joylangach sayt (`/healthz`, yangi fayllar) tekshiriladi.

`.env`, maxfiy kalitlar va ishga aloqasi yo‘q fayllar commit qilinmaydi.

## Loyiha haqida qisqacha

- Server: Flask (`app.py`), kirish — `auth.py` (Telegram, Google OAuth 2.0; kirish majburiy, har tashrifda
  qayta so‘raladi), xavfsizlik — `security.py`, imtihon va sertifikat — `exam.py`, baza — `db.py`
  (PostgreSQL yoki SQLite), natijalarni saqlash — `progress.py`.
- Loyiha kodidagi o‘zbekcha izoh va interfeys matnlari yangilangan yozuvda (ō, ḡ, ş, ç) — kod ichida shu
  uslubni saqlang. Hisobot esa standart lotin yozuvida.
- Testlar: `python -m pytest -q tests` — har o‘zgarishdan keyin ishga tushiring.
- Joylashtirish: `main` tarmog‘iga push qilinganda Render.com avtomatik yangilaydi (DEPLOY.md).
