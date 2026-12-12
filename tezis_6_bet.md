UO‘K 37.016:004.42

# MAKTAB O‘QUVCHILARIGA DASTURLASHNI O‘QITISHDA INTERAKTIV ELEKTRON TA’LIM PLATFORMASINI ISHLAB CHIQISH VA QO‘LLASH METODIKASI (“YOSH DASTURCHI” PLATFORMASI MISOLIDA)

Muallif: ____________________________________________

Lavozimi, tashkilot, e-mail: ______________________________

## Annotatsiya

Maqolada umumta’lim maktablarida dasturlashni o‘qitish uchun muallif tomonidan yaratilgan “Yosh dasturchi” interaktiv elektron ta’lim platformasining dasturiy arxitekturasi va o‘qitish metodikasi yoritilgan. Platforma 1–11-sinflar uchun bosqichma-bosqich tuzilgan 34 ta dars, 14 ta ta’limiy o‘yin, 13 ta jonli vizual model va 290 ta test savolini o‘zbek, rus va ingliz tillarida taqdim etadi. Python, Scratch, C++ va JavaScript kodlarini o‘rnatishsiz, bevosita brauzerda bajarish imkoniyati amalga oshirilgan, platforma esa PWA sifatida mobil qurilmalarga o‘rnatiladi va internetsiz ham ishlaydi. Python/Flask, PostgreSQL/SQLite, REST API va PWA texnologiyalariga asoslangan yechimlar tahlil qilingan, an’anaviy o‘qitish bilan qiyosiy taqqoslash berilgan hamda platformaning algoritmik tafakkurni rivojlantirishdagi imkoniyatlari asoslangan hamda amaliy tavsiyalar berilgan.

**Kalit so‘zlar:** dasturlashni o‘qitish, interaktiv elektron ta’lim, algoritmik tafakkur, brauzerda kod bajarish, geymifikatsiya, Scratch, Python, PWA.

#### РАЗРАБОТКА И МЕТОДИКА ПРИМЕНЕНИЯ ИНТЕРАКТИВНОЙ ЭЛЕКТРОННОЙ ОБРАЗОВАТЕЛЬНОЙ ПЛАТФОРМЫ ДЛЯ ОБУЧЕНИЯ ШКОЛЬНИКОВ ПРОГРАММИРОВАНИЮ (НА ПРИМЕРЕ ПЛАТФОРМЫ «YOSH DASTURCHI»)

## Аннотация

В статье рассматриваются разработанные автором программная архитектура и методика применения интерактивной образовательной платформы «Yosh dasturchi», созданной для обучения программированию в общеобразовательной школе. Платформа включает 34 урока, выстроенных поэтапно для 1–11 классов, 14 обучающих игр, 13 интерактивных визуальных моделей и 290 тестовых вопросов на узбекском, русском и английском языках. Реализовано выполнение кода на Python, Scratch, C++ и JavaScript непосредственно в браузере без установки программ; как PWA платформа устанавливается на мобильные устройства и работает без интернета. Проанализированы решения на базе Python/Flask, PostgreSQL/SQLite, REST API и PWA, приведено сравнение с традиционным обучением и обоснованы возможности платформы для развития алгоритмического мышления учащихся, даны практические рекомендации.

**Ключевые слова:** обучение программированию, интерактивное электронное обучение, алгоритмическое мышление, выполнение кода в браузере, геймификация, Scratch, Python, PWA.

#### DEVELOPMENT AND APPLICATION METHODOLOGY OF AN INTERACTIVE E-LEARNING PLATFORM FOR TEACHING PROGRAMMING TO SCHOOL STUDENTS (THE CASE OF THE “YOSH DASTURCHI” PLATFORM)

## Annotation

The article presents the software architecture and teaching methodology of “Yosh dasturchi”, an interactive e-learning platform developed for teaching programming in general secondary schools. The platform offers 34 lessons sequenced for grades 1–11, 14 educational games, 13 interactive visual models and 290 quiz questions in Uzbek, Russian and English. Python, Scratch, C++ and JavaScript code can be executed directly in the browser without installing any software, and as a PWA the platform can be installed on mobile devices and used offline. Solutions based on Python/Flask, PostgreSQL/SQLite, a REST API and Progressive Web App technology are analysed, the platform is compared with traditional instruction, and its potential for developing students’ algorithmic thinking is substantiated.

**Keywords:** programming education, interactive e-learning, algorithmic thinking, in-browser code execution, gamification, Scratch, Python, PWA.

## 1. Kirish va mavzuning dolzarbligi

O‘zbekiston Respublikasining “Ta’lim to‘g‘risida”gi Qonuni [1] hamda “Raqamli O‘zbekiston — 2030” strategiyasi [3] raqamli savodxonlik va dasturlash ko‘nikmalarini umumta’lim maktabidan boshlab shakllantirishni ustuvor vazifa sifatida belgilaydi, xalq ta’limini rivojlantirish konsepsiyasi va qarorlar esa o‘qitish mazmunini yangilashni talab etadi [2; 4]. J. Wing ta’kidlaganidek, hisoblash (algoritmik) tafakkur o‘qish, yozish va hisoblash kabi har bir o‘quvchi uchun zarur tayanch ko‘nikmadir [12].

Amaliyotda esa quyidagi muammolar mavjud. Birinchidan, statik darslik matni dastur bajarilishini ko‘rsata olmaydi: o‘quvchi o‘zgaruvchi qiymatining o‘zgarishi yoki siklning har bir qadamini faqat tasavvur qiladi. Ikkinchidan, dasturlash muhitlarini maktab va uy kompyuterlariga o‘rnatish qiyin, mobil qurilmalarda esa deyarli imkonsiz. Uchinchidan, sifatli interaktiv resurslarning aksariyati ingliz tilida bo‘lib, o‘zbek tilidagi metodik ta’minlangan materiallar yetishmaydi. To‘rtinchidan, boshlang‘ich sinflardagi vizual (blokli) dasturlashdan yuqori sinflardagi matnli tillarga o‘tish uzluksiz metodik zanjirga ega emas. Bu holatlar darhol natija va qayta aloqa beradigan interaktiv ta’lim muhitini yaratishni taqozo etadi.

## 2. Ishning maqsadi va vazifalari

Ishning maqsadi — 1–11-sinf o‘quvchilariga dasturlashni bosqichma-bosqich o‘qitish uchun ko‘p tilli, o‘rnatishsiz ishlaydigan interaktiv elektron ta’lim platformasini ishlab chiqish va uni qo‘llash metodikasini asoslash. Quyidagi vazifalar hal etildi:

1. ScratchJr va Scratch’dan Python, C++ va JavaScript’gacha uzluksiz o‘quv mazmunini sinflar kesimida loyihalash.
2. To‘rt tildagi kodni brauzerda xavfsiz bajaradigan dasturiy modullarni yaratish.
3. Asosiy tushunchalarni jonli vizual modellar orqali ochib beruvchi vidjetlar yaratish.
4. Mavzularga bog‘langan ta’limiy o‘yinlar va testlar asosida geymifikatsiya tizimini shakllantirish.
5. Platformani uch tilda, jumladan o‘zbek lotin alifbosining yangilangan variantida taqdim etish.
6. Mobil qurilmalarga moslashuvchan, oflayn ishlaydigan bulutli arxitektura yaratish.

## 3. Platformaning dasturiy arxitekturasi va texnologik yechimlari

Mijoz-server arxitekturasining server qismi Python tilidagi Flask freymvorkida yozilgan (`app.py`): sahifalar til prefiksli marshrutlar orqali beriladi (`/uz/kitob/…`, `/ru/sinflar/…`), jami 23 ta marshrut mavjud. O‘quv mazmuni koddan alohida, Markdown fayllarida saqlanadi (`content/`, uch tilda 135 ta fayl). `render.py` moduli ularni HTML’ga aylantirishda o‘ziga xos kengaytmalarni qo‘llaydi: bir nechta tildagi kod tablari, test bloklari, Mermaid blok-sxemalari, Scratch bloklari va interaktiv vidjetlar. Bu metodist o‘qituvchiga dasturlash bilimisiz yangi dars qo‘shish imkonini beradi.

Ma’lumotlar qatlami (`db.py`) ikki rejimda ishlaydi: `DATABASE_URL` muhit o‘zgaruvchisi berilsa, bulutli PostgreSQL (Neon) bazasiga ulanadi, aks holda lokal SQLite faylidan foydalanadi. Ulanishlar hovuzi tufayli bir xil kod ikkala bazada ishlaydi. Sharhlar, reytinglar va ko‘rishlar statistikasi REST API (`/api/reviews`, `/api/views` va b.) orqali boshqariladi. Foydalanuvchi xabarlari Telegram Bot API orqali administratorga real vaqtda yetkaziladi. Spam va begona so‘rovlardan himoya joriy etilgan.

Python kodi WebAssembly’ga kompilyatsiya qilingan Pyodide interpretatori yordamida bevosita brauzerda bajariladi. JavaScript kodi asosiy sahifadan to‘liq ajratilgan “sandbox” iframe ichida ishlaydi; cheksiz sikllar avtomatik to‘xtatiladi. C++ kodi onlayn kompilyator orqali kiritish (`cin`) ma’lumotlari bilan kompilyatsiya qilinadi. Scratch bloklari uchun maxsus interpretator yozilgan bo‘lib, u uch tildagi blok matnini tahlil qiladi va sahnada animatsiya bilan bajaradi.

Platforma Progressive Web App (PWA) texnologiyasida ishlab chiqilgan: manifest va service worker orqali uni telefon ekraniga ilova sifatida o‘rnatish mumkin, ilgari ochilgan darslar esa internetsiz ham ochiladi. Interfeys 320–1920 piksellik ekranlarga moslashtirilgan. Ko‘p tillilik `i18n.py` modulidagi 170 ta interfeys kaliti orqali ta’minlanadi. O‘zbekcha matnlar o‘, g‘, sh, ch o‘rniga ō, ḡ, ş, ç belgilaridan foydalanuvchi yangilangan lotin alifbosi variantida berilgan. Qidiruv tizimi ikkala yozuvni teng tushunadi. Tizim sifati 47 ta avtomatlashtirilgan test bilan nazorat qilinadi.

## 4. O‘qitish metodikasi va interaktiv imkoniyatlar

O‘quv mazmuni S. Papert asos solgan konstruksionizm g‘oyasiga [9] va “oddiydan murakkabga” didaktik tamoyiliga tayanadi. 1–2-sinflarda (6–8 yosh) “unplugged” mashg‘ulotlar va ScratchJr yordamida ketma-ketlik va takrorlash shakllantiriladi [5]. 3–5-sinflarda Scratch orqali hodisalar, shartlar, o‘zgaruvchilar va xabarlar o‘rganiladi [10]. 5-sinfda Scratch blokidan Python qatoriga ko‘prik quriladi. 6–7-sinflarda Python, Turtle grafikasi va Tinkercad’da 3D modellashtirish o‘rganiladi. 8–9-sinflarda HTML, CSS, JavaScript va SQL, 10-sinfda C++ hamda saralash va qidirish algoritmlari o‘tiladi. 11-sinfda rekursiya, OOP, VPython va Blender’da 3D grafika va sun’iy intellekt asoslari beriladi. “Kitob” qismidagi 10 ta bob esa chuqurlashtirilgan Python yo‘lini tashkil etadi.

Har bir dars yagona tuzilmaga ega: hayotiy misol, nazariya, blok-sxema, “Uch tilda kod” bo‘limi va test. Masalan, “Ichma-ich sikllar” darsida kinozaldan bo‘sh joy qidirish masalasi Python, Scratch, C++ va JavaScript’da yonma-yon beriladi. O‘quvchi kodni o‘zgartirib, darhol natijani ko‘radi. Bu sintaksisdan ko‘ra algoritm mohiyatini tushunishga xizmat qiladi. Xato yuz berganda platforma uni o‘zbek tilida tushuntiradi, masalan: “Qavs yoki qo‘shtirnoq yopilmagan” yoki “Dastur juda uzoq ishladi — ehtimol, cheksiz sikl”.

Vizuallashtirish algoritmlarni o‘zlashtirishda samarali vosita ekani tadqiqotlarda tasdiqlangan [8; 11]. Platformadagi 13 ta vidjet — “o‘zgaruvchi qutisi”, “sikl animatori”, “funksiya mashinasi”, “ro‘yxat vizualizatori” va boshqalar — abstrakt tushunchalarni ko‘rinadigan jarayonga aylantiradi.

Geymifikatsiya [7] 14 ta o‘yin orqali amalga oshiriladi. O‘yinlar mavzularga bog‘langan: “Robot yo‘li” — algoritm tuzish, “Kodni yig‘” — Parsons masalalari, “Sikl ustasi” — `range()`, “Xato ovchisi” — debugging, “Toshbaqa rassom” — Turtle grafikasi. Yulduzlar, darajalar va o‘zlashtirilgan darslar ko‘rsatkichi ichki motivatsiyani qo‘llab-quvvatlaydi. Sharh va reyting tizimi esa o‘quvchiga refleksiya imkonini beradi, o‘qituvchiga mazmunni takomillashtirish uchun teskari aloqa yetkazadi.

## 5. Pedagogik samaradorlik va kutilayotgan natijalar

Ikki yondashuvning qiyosiy tahlili 1-jadvalda keltirilgan.

**1-jadval. An’anaviy va interaktiv platforma asosidagi o‘qitishning qiyosiy tahlili**

| Mezon | An’anaviy o‘qitish | “Yosh dasturchi” platformasi |
|---|---|---|
| Kodni bajarish | Kompyuter sinfidagi muhitda | Istalgan qurilmada, brauzerda |
| Qayta aloqa | Tekshiruvgacha kechikadi | Darhol: natija, xato izohi, test |
| Vizuallashtirish | Statik matn va rasm | Jonli vidjetlar, blok-sxemalar |
| Tillar uzluksizligi | Alohida, bog‘lanmagan kurslar | Bitta masala to‘rt tilda yonma-yon |
| Motivatsiya | Baho | O‘yinlar, yulduzlar, progress |
| Til qamrovi | Ko‘pincha bitta til | O‘zbek, rus, ingliz |
| Mustaqil ta’lim | Darslikka bog‘liq | Uyda, telefonda, oflayn |

Platformani qo‘llash natijasida quyidagilar kutiladi: o‘quvchilarda algoritmni bosqichlarga ajratish, natijani oldindan bashorat qilish va xatoni topish ko‘nikmalarining rivojlanishi; vizual dasturlashdan matnli tillarga o‘tishdagi qiyinchiliklarning kamayishi; mustaqil amaliy mashg‘ulotlar hajmining ortishi. Samaradorlikni tekshirish uchun tajriba va nazorat guruhlarida K. Brennan va M. Resnick taklif etgan hisoblash tafakkuri mezonlari [6] asosida dastlabki va yakuniy testlar hamda platformadagi test va o‘yin ko‘rsatkichlari tahlili rejalashtirilgan.

## 6. Xulosa va tavsiyalar

“Yosh dasturchi” platformasi dasturlashni o‘qitishdagi asosiy muammolarni — statik mazmun, dasturiy ta’minot o‘rnatish zarurati, til to‘sig‘i va bosqichlar uzilishini — yagona interaktiv muhitda hal etadi va o‘quvchining faol, amaliy ta’lim olishini ta’minlaydi. Kengaytiriladigan arxitektura uni maktab amaliyotiga keng joriy etish imkonini beradi.

Platformani rivojlantirish bo‘yicha quyidagilar tavsiya etiladi: o‘qituvchi kabineti va sinf bo‘yicha natijalar monitoringini yaratish; avtomatik tekshiriladigan amaliy topshiriqlar bazasini kengaytirish; 3D modellashtirish va sun’iy intellekt bo‘yicha interaktiv vidjetlar qo‘shish; platformani pedagogik tajriba-sinovdan o‘tkazib, natijalar asosida Davlat ta’lim standartlariga muvofiq metodik qo‘llanma tayyorlash.

## Foydalanilgan adabiyotlar

1. O‘zbekiston Respublikasining “Ta’lim to‘g‘risida”gi Qonuni. 2020-yil 23-sentyabr, O‘RQ-637-son // lex.uz.
2. O‘zbekiston Respublikasi Prezidentining “O‘zbekiston Respublikasi xalq ta’limi tizimini 2030-yilgacha rivojlantirish konsepsiyasini tasdiqlash to‘g‘risida”gi PF-5712-son Farmoni. 2019-yil 29-aprel // lex.uz.
3. O‘zbekiston Respublikasi Prezidentining “«Raqamli O‘zbekiston — 2030» strategiyasini tasdiqlash va uni samarali amalga oshirish chora-tadbirlari to‘g‘risida”gi PF-6079-son Farmoni. 2020-yil 5-oktyabr // lex.uz.
4. O‘zbekiston Respublikasi Prezidentining “Ta’lim-tarbiya tizimini yanada takomillashtirishga oid qo‘shimcha chora-tadbirlar to‘g‘risida”gi PQ-4884-son Qarori. 2020-yil 6-noyabr // lex.uz.
5. Bers M. U. Coding as a Playground: Programming and Computational Thinking in the Early Childhood Classroom. — New York: Routledge, 2018.
6. Brennan K., Resnick M. New frameworks for studying and assessing the development of computational thinking // Proceedings of the 2012 Annual Meeting of the American Educational Research Association. — Vancouver, 2012. — P. 1–25.
7. Deterding S., Dixon D., Khaled R., Nacke L. From game design elements to gamefulness: defining “gamification” // Proceedings of the 15th International Academic MindTrek Conference. — Tampere, 2011. — P. 9–15.
8. Hundhausen C. D., Douglas S. A., Stasko J. T. A meta-study of algorithm visualization effectiveness // Journal of Visual Languages and Computing. — 2002. — Vol. 13, No. 3. — P. 259–290.
9. Papert S. Mindstorms: Children, Computers, and Powerful Ideas. — New York: Basic Books, 1980. — 230 p.
10. Resnick M., Maloney J., Monroy-Hernández A. et al. Scratch: Programming for All // Communications of the ACM. — 2009. — Vol. 52, No. 11. — P. 60–67.
11. Sorva J., Karavirta V., Malmi L. A review of generic program visualization systems for introductory programming education // ACM Transactions on Computing Education. — 2013. — Vol. 13, No. 4. — Article 15.
12. Wing J. M. Computational thinking // Communications of the ACM. — 2006. — Vol. 49, No. 3. — P. 33–35.
