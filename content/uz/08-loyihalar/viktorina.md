Har bir darsimiz oxirida “Ōzingizni tekşiring” testi bor: savol, variantlar, tōḡri javob va izoh. Endi ōzimiz ana şunday **viktorina ilovasini** yaratamiz! Ilova savollarni rōyxatdan oladi, ularni aralaştiradi, javoblarni tekşiradi, oçko hisoblaydi va oxirida **baho** qōyadi. Bu kitobning yakuniy loyihasi: unda rōyxatlar, luḡatlar, sikllar, şartlar, funksiyalar va `random` birgalikda işlaydi.

## Savollar rōyxati bilan işlaş

### Savolni qanday saqlaş kerak?

Har bir savolda bir neçta ma’lumot bor: matn, variantlar, tōḡri javob va izoh. Ularni bitta **luḡatda** saqlaymiz, barça savollarni esa **luḡatlar rōyxatida**:

```python
SAVOLLAR = [
    {
        "savol": "Python’da rōyxat indeksi neçadan boşlanadi?",
        "variantlar": ["0", "1", "-1", "10"],
        "javob": 0,                    # tōḡri variant indeksi
        "izoh": "Indekslar 0 dan boşlanadi.",
    },
    # ... yana savollar
]
```

| Tuzilma | Nima saqlaydi | Murojaat |
|---|---|---|
| `SAVOLLAR` | Barça savollar rōyxati | `SAVOLLAR[0]` — birinçi savol |
| `SAVOLLAR[0]` | Bitta savol luḡati | `SAVOLLAR[0]["savol"]` — matni |
| `SAVOLLAR[0]["variantlar"]` | Variantlar rōyxati | `SAVOLLAR[0]["variantlar"][1]` — ikkinçi variant |

:::tip Ma’lumot va kodni ajrating
Savollar koddan alohida saqlansa, yangi savol qōşiş uçun dasturni ōzgartiriş şart emas — faqat rōyxatga yana bitta luḡat qōşiladi. Katta ilovalarda savollar alohida faylda (JSON) yoki ma’lumotlar bazasida saqlanadi.
:::

### Savollarni aralaştiriş va kōrsatiş

- `random.shuffle(savollar)` — har safar savollar tartibi boşqaça bōladi (6.4-dars). Asl rōyxat buzilmasligi uçun avval nusxa olinadi: `savollar = SAVOLLAR.copy()` (5.2-dars).
- `enumerate(variantlar)` — variantlarni `A`, `B`, `C`, `D` harflari bilan çiqariş uçun indeks beradi: `"ABCD"[i]`.
- Foydalanuvçi harf kiritadi: `"b"` → `.upper()` → `"B"` → `"ABCD".index("B")` → `1`.

## Yakuniy natija va baholaş

Ōyin oxirida natijani **foizga** aylantirib, baho qōyamiz:

| Tōḡri javoblar | Baho | Xabar |
|---|---|---|
| 90% va yuqori | 5 | A’lo! Siz haqiqiy dasturçisiz! |
| 70–89% | 4 | Yaxşi! Biroz takrorlaş kifoya |
| 50–69% | 3 | Qoniqarli. Xato qilingan mavzularni qayta ōqing |
| 50% dan kam | 2 | Darslarni yana bir bor kōrib çiqing |

Bundan taşqari, **xato qilingan savollar** rōyxati saqlanadi va oxirida tōḡri javoblari bilan kōrsatiladi — bu eng foydali qism, çunki ōquvçi nimani takrorlaş kerakligini kōradi.

:::warning Foiz hisoblaşda bōliş
`togri / jami * 100` — Python 3 da `/` har doim kasr natija beradi, şuning uçun tōḡri işlaydi. Lekin `jami` 0 bōlsa (savollar rōyxati bōş), `ZeroDivisionError` çiqadi — 8.2-darsdagi kabi oldindan tekşiring.
:::

## Hayotiy misol: sinf uçun dasturlaş viktorinasi

Ōqituvçi çorak oxirida 7-sinf ōquvçilari uçun takrorlaş viktorinasini ōtkazmoqçi. Har bir ōquvçi kompyuterda ilovani işga tuşiradi, savollarga javob beradi va oxirida bahosini hamda xatolar rōyxatini kōradi. Savollar tartibi har bir ōquvçida turliça, şuning uçun “kōçiriş” qiyin.

## Blok-sxema

```mermaid
flowchart TD
    A(["Boşlaş"]) --> B["savollar = SAVOLLAR nusxasi, shuffle"]
    B --> C["togri = 0, xatolar = []"]
    C --> D{"yana savol bormi?"}
    D -- "Ha" --> E[/"savol va A, B, C, D variantlarini çiqariş"/]
    E --> F[/"javobni kiritiş"/]
    F --> G{"tōḡri harfmi?"}
    G -- "Yōq" --> F
    G -- "Ha" --> H{"javob == tōḡri javob ?"}
    H -- "Ha" --> I["togri += 1"]
    H -- "Yōq" --> J["xatolar.append(savol)"]
    I --> D
    J --> D
    D -- "Yōq" --> K["foiz = togri / jami * 100"]
    K --> L[/"baho, foiz va xatolarni çiqariş"/]
    L --> Z(["Tugaş"])
```

## Uç tilda kod

:::tabs
```python-run
import random

SAVOLLAR = [
    {"savol": "Rōyxat indeksi neçadan boşlanadi?", "variantlar": ["1", "0", "-1", "10"],
     "javob": 1, "izoh": "Python’da indekslar 0 dan boşlanadi."},
    {"savol": "Funksiya qaysi kalit sōz bilan yaratiladi?", "variantlar": ["func", "function", "def", "fn"],
     "javob": 2, "izoh": "def — define (aniqlaş) sōzidan."},
    {"savol": "len('salom') nimaga teng?", "variantlar": ["4", "5", "6", "Xato"],
     "javob": 1, "izoh": "‘salom’ sōzida 5 ta harf bor."},
    {"savol": "Bōş tōplam qanday yaratiladi?", "variantlar": ["{}", "[]", "set()", "()"],
     "javob": 2, "izoh": "{} — bōş luḡat, set() — bōş tōplam."},
    {"savol": "random.randint(1, 3) qaysi sonni qaytara olmaydi?", "variantlar": ["1", "2", "3", "4"],
     "javob": 3, "izoh": "randint(a, b) — a dan b gaça, ikkalasi ham kiradi."},
]
HARFLAR = "ABCD"

def baho_qoy(foiz):
    if foiz >= 90: return 5, "A’lo! Siz haqiqiy dasturçisiz! 🏆"
    if foiz >= 70: return 4, "Yaxşi! Biroz takrorlaş kifoya 👍"
    if foiz >= 50: return 3, "Qoniqarli. Xato mavzularni qayta ōqing 📖"
    return 2, "Darslarni yana bir bor kōrib çiqing 💪"

def javob_ol():
    while True:
        harf = input("Javobingiz (A/B/C/D): ").strip().upper()
        if len(harf) == 1 and harf in HARFLAR:
            return HARFLAR.index(harf)
        print("Faqat A, B, C yoki D harfini kiriting.")

savollar = SAVOLLAR.copy()
random.shuffle(savollar)
togri, xatolar = 0, []

for raqam, s in enumerate(savollar, start=1):
    print(f"\n{raqam}/{len(savollar)}. {s['savol']}")
    for i, variant in enumerate(s["variantlar"]):
        print(f"   {HARFLAR[i]}) {variant}")
    if javob_ol() == s["javob"]:
        togri += 1
        print("✅ Tōḡri!")
    else:
        xatolar.append(s)
        print(f"❌ Notōḡri. Tōḡri javob: {HARFLAR[s['javob']]}")

foiz = togri / len(savollar) * 100
baho, xabar = baho_qoy(foiz)
print(f"\nNatija: {togri}/{len(savollar)} ({foiz:.0f}%) — baho: {baho}. {xabar}")
for s in xatolar:
    print(f" • {s['savol']} → {s['variantlar'][s['javob']]} ({s['izoh']})")
```
```scratch
event: ▶ bosilganda
variables: togri ni `0` ga tenglaş
variables: i ni `1` ga tenglaş
control: (savollar uzunligi) marta takrorlaş
  sensing: (savollar ning i-elementi) deb sōraş va kutiş
  control: agar ((javob) = (javoblar ning i-elementi)) bōlsa
    variables: togri ni `1` ga ōzgartiriş
    looks: `Tōḡri!` ni `1` soniya de
  control: aks holda
    looks: (`Tōḡri javob: ` va (javoblar ning i-elementi) ni birlaştiriş) ni `2` soniya de
  variables: i ni `1` ga ōzgartiriş
variables: foiz ni (((togri) / (savollar uzunligi)) * `100`) ga tenglaş
looks: (`Natija: ` va foiz va `%` ni birlaştiriş) de
```
```cpp
#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <random>
#include <cctype>
using namespace std;

struct Savol {                     // luḡat ōrniga struktura
    string matn;
    vector<string> variantlar;
    int javob;
};

int main() {
    vector<Savol> savollar = {
        {"Rōyxat indeksi neçadan boşlanadi?", {"1", "0", "-1", "10"}, 1},
        {"Funksiya qaysi sōz bilan yaratiladi?", {"func", "function", "def", "fn"}, 2},
        {"len(\"salom\") = ?", {"4", "5", "6", "Xato"}, 1},
    };
    shuffle(savollar.begin(), savollar.end(), mt19937(random_device{}()));

    int togri = 0;
    for (const Savol &s : savollar) {
        cout << s.matn << endl;
        for (int i = 0; i < 4; i++) cout << "  " << char('A' + i) << ") " << s.variantlar[i] << endl;
        char harf;
        cin >> harf;
        if (toupper(harf) - 'A' == s.javob) { togri++; cout << "Tōḡri!" << endl; }
        else cout << "Notōḡri. Javob: " << char('A' + s.javob) << endl;
    }
    double foiz = 100.0 * togri / savollar.size();
    cout << "Natija: " << togri << "/" << savollar.size() << " (" << foiz << "%)" << endl;
}
```
:::

:::note Boşqa tillarda ma’lumot tuzilmasi
Scratch’da savollar va javoblar ikkita parallel rōyxatda saqlanadi (`savollar`, `javoblar`). C++ da esa bir neçta har xil turdagi maydonni birlaştiriş uçun **struktura (`struct`)** işlatiladi — u Python’dagi luḡatning qat’iy turdagi ōxşaşi.
:::

## Kodni batafsil tuşuntiriş

- `SAVOLLAR` — **luḡatlar rōyxati**. `s['savol']`, `s['variantlar']`, `s['javob']` — bitta savolning qismlari. Tōḡri javob matn emas, **indeks** sifatida saqlangan — bu harf bilan soliştirişni osonlaştiradi.
- `SAVOLLAR.copy()` + `random.shuffle(savollar)` — nusxani aralaştiramiz, asl rōyxat tartibi saqlanadi.
- `enumerate(savollar, start=1)` — savol raqami (`1/5`, `2/5`), `enumerate(s["variantlar"])` esa variant indeksini beradi; `HARFLAR[i]` uni harfga aylantiradi.
- `javob_ol()` — faqat tōḡri harf kelgunça sōraydi va harfni indeksga aylantirib **qaytaradi**: `"C"` → `2`.
- `xatolar.append(s)` — butun savol luḡati saqlanadi, şuning uçun oxirida savol matnini, tōḡri javobni va izohni kōrsatiş mumkin.
- `baho_qoy(foiz)` — ikki qiymat qaytaradi: baho va xabar (6.3-dars). Şartlar katta foizdan kiçigiga qarab tekşiriladi — tartib muhim!
- `if foiz >= 90: return 5, "..."` — qisqa `if` bir qatorda: tana bitta qatordan iborat bōlsa, şunday yoziş mumkin.

## Amaliy maşqlar

1. **Ōz viktorinangiz.** Sevimli fan (tarix, geografiya, biologiya) bōyiça kamida 8 ta savol tuzing va ilovaga qōşing. Har safar savollardan faqat 5 tasi tasodifiy tanlansin (`random.sample`).
2. **Variantlarni aralaştiriş.** Savollar bilan birga har bir savol **variantlarini** ham aralaştiring. Bunda tōḡri javob indeksi ōzgaradi — uni qanday qayta topiş kerakligini ōylab kōring (maslahat: tōḡri javob **matnini** eslab qoling va aralaştirilgan rōyxatda `.index()` bilan qidiring).
3. **Vaqt va rekord.** `time.time()` yordamida har bir savolga ketgan vaqtni ōlçang; 10 soniyadan tez tōḡri javob uçun 2 oçko, sekinroq tōḡri javob uçun 1 oçko bering. Ōyin oxirida eng yuqori natijani (rekordni) kōrsating va yangi rekord ōrnatilsa tabriklang.

:::quiz
? `s = {"savol": "2+2?", "variantlar": ["3", "4", "5"], "javob": 1}` bōlsa, tōḡri javob matni qanday olinadi?
- `s["javob"]`
+ `s["variantlar"][s["javob"]]`
- `s["variantlar"][1][1]`
- `s[1]`
> Avval `s["javob"]` indeksni (`1`) beradi, sōng şu indeks bōyiça variant olinadi: `"4"`.
? Nima uçun `random.shuffle(SAVOLLAR)` ōrniga avval `SAVOLLAR.copy()` qilinadi?
+ Asl savollar rōyxatining tartibi buzilmasligi uçun
- `shuffle` faqat nusxada işlaydi
- Savollar sonini kōpaytiriş uçun
- Tezroq işlaşi uçun
> `shuffle` rōyxatni joyida ōzgartiradi; nusxa olinsa, asl rōyxat ōzgarmay qoladi.
? 5 ta savoldan 4 tasiga tōḡri javob berildi. Jadval bōyiça baho qanday?
- 5
+ 4
- 3
- 2
> 4 / 5 × 100 = 80% — bu 70–89% oraliḡi, baho 4.
:::
