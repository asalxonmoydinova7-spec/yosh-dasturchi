“Toş, qayçi, qoḡoz” — dunyodagi eng maşhur ōyinlardan biri: toş qayçini sindiradi, qayçi qoḡozni kesadi, qoḡoz toşni ōraydi. Qoidasi oddiy, lekin uni dasturga aylantiriş uçun **tasodif** (`random`), **şartlar**, **luḡat**, **sikl** va **funksiyalar** birgalikda işlaşi kerak. Bu loyihada kompyuterga qarşi ōynaladigan, oçko hisoblaydigan tōliq ōyin yaratamiz.

## Kompyuter tanlovi (random)

### Kompyuter qanday “ōylaydi”?

Kompyuter odamga ōxşab qaror qabul qilmaydi. Adolatli ōyin uçun u uçta variantdan birini **tasodifiy** tanlaşi kerak — har birining ehtimoli `1/3`. Buning uçun 6.4-darsdagi `random.choice()` ayni muddao:

```python-run
import random

VARIANTLAR = ["toş", "qayçi", "qoḡoz"]
for _ in range(5):
    print("Kompyuter tanladi:", random.choice(VARIANTLAR))
```

### Foydalanuvçi tanlovini tekşiriş

Odam esa xato yozişi mumkin: `"Toş"`, `" toş "`, `"t"` yoki umuman `"daraxt"`. “Aqlli” ōyin kiritişni **tozalaydi** (2.4-dars) va qisqa javoblarni ham tuşunadi:

| Kiritilgan | Tozalangandan keyin | Natija |
|---|---|---|
| `" Toş "` | `"toş"` | ✅ qabul |
| `"q"` | `"qayçi"` (qisqartma) | ✅ qabul |
| `"g"` | `"qoḡoz"` | ✅ qabul |
| `"daraxt"` | — | ❌ qayta sōraş |

:::note Psevdotasodif va adolat
`random.choice` har bir variantni teng ehtimol bilan tanlaydi. 300 ōyinda kompyuter taxminan 100 tadan toş, qayçi va qoḡoz tanlaydi. Şuning uçun uzoq muddatda heç kim ustunlikka ega bōlmaydi — faqat odamlar “naqş”ga tuşib qoladi (masalan, ketma-ket ikki marta bir xilini tanlamaslik).
:::

## Ḡolibni aniqlaş va oçko hisoblaş

### Qoidalarni luḡatda saqlaş

Ḡolibni `if/elif` bilan aniqlaş mumkin, lekin 9 ta holatni (3 × 3) yoziş uzun va xatoga moyil. Aqlliroq yōl — **kim kimni yengişini** luḡatda saqlaş:

```python
YENGADI = {"toş": "qayçi", "qayçi": "qoḡoz", "qoḡoz": "toş"}
```

Endi qoida bitta qatorga siḡadi:

1. Tanlovlar bir xil bōlsa — **durang**.
2. `YENGADI[odam] == kompyuter` bōlsa — **odam yutdi**.
3. Aks holda — **kompyuter yutdi**.

### Oçko hisoblaş

Oçkolarni alohida ōzgaruvçilarda emas, **luḡatda** saqlaş qulay: `hisob = {"odam": 0, "kompyuter": 0, "durang": 0}`. Har raunddan keyin ḡolib kalitning qiymati 1 ga oşiriladi: `hisob[golib] += 1`.

:::tip Funksiya faqat bitta iş qilsin
`golib(odam, kompyuter)` funksiyasi faqat ḡolibni **qaytaradi** (`"odam"`, `"kompyuter"` yoki `"durang"`) — u heç narsa çiqarmaydi va oçkoni ōzgartirmaydi. Şuning uçun uni alohida sinaş oson va boşqa ōyinlarda ham qayta işlatiş mumkin.
:::

## Hayotiy misol: tanaffusdagi turnir

Sinfda tanaffusda “3 yutuqqaça” turnir ōtkaziladi: kim birinçi bōlib 3 marta yutsa, ōşa ḡolib. Dasturimiz ham şunday işlaydi: raundlar soni oldindan noma’lum, şuning uçun `while` sikli kerak; har raunddan keyin hisob kōrsatiladi.

## Blok-sxema

```mermaid
flowchart TD
    A(["Boşlaş"]) --> B["hisob = odam:0, kompyuter:0"]
    B --> C{"kimdir 3 ga yetdimi?"}
    C -- "Ha" --> M[/"Turnir ḡolibini e’lon qiliş"/]
    C -- "Yōq" --> D[/"odam tanlovini kiritiş"/]
    D --> E{"tōḡri variantmi?"}
    E -- "Yōq" --> D
    E -- "Ha" --> F["kompyuter = random.choice(VARIANTLAR)"]
    F --> G{"odam == kompyuter ?"}
    G -- "Ha" --> H["durang"]
    G -- "Yōq" --> I{"YENGADI[odam] == kompyuter ?"}
    I -- "Ha" --> J["hisob[odam] += 1"]
    I -- "Yōq" --> K["hisob[kompyuter] += 1"]
    H --> L[/"raund natijasi va hisob"/]
    J --> L
    K --> L
    L --> C
    M --> Z(["Tugaş"])
```

## Uç tilda kod

:::tabs
```python-run
import random

VARIANTLAR = ["toş", "qayçi", "qoḡoz"]
QISQA = {"t": "toş", "q": "qayçi", "g": "qoḡoz"}
YENGADI = {"toş": "qayçi", "qayçi": "qoḡoz", "qoḡoz": "toş"}
BELGI = {"toş": "✊", "qayçi": "✌️", "qoḡoz": "✋"}
YUTISH = 3

def tanlov_ol():
    while True:
        javob = input("Toş (t), qayçi (q) yoki qoḡoz (g)? ").strip().lower()
        javob = QISQA.get(javob, javob)
        if javob in VARIANTLAR:
            return javob
        print("Bunday variant yōq, qaytadan urinib kōring.")

def golib(odam, kompyuter):
    if odam == kompyuter:
        return "durang"
    if YENGADI[odam] == kompyuter:
        return "odam"
    return "kompyuter"

hisob = {"odam": 0, "kompyuter": 0, "durang": 0}
raund = 0
while hisob["odam"] < YUTISH and hisob["kompyuter"] < YUTISH:
    raund += 1
    odam = tanlov_ol()
    kompyuter = random.choice(VARIANTLAR)
    natija = golib(odam, kompyuter)
    hisob[natija] += 1
    xabar = {"odam": "Siz yutdingiz! 🎉", "kompyuter": "Kompyuter yutdi 🤖", "durang": "Durang 🤝"}[natija]
    print(f"{raund}-raund: {BELGI[odam]} {odam} vs {BELGI[kompyuter]} {kompyuter} → {xabar}")
    print(f"   Hisob: siz {hisob['odam']} — {hisob['kompyuter']} kompyuter (durang: {hisob['durang']})")

print("🏆 Turnir ḡolibi:", "SIZ!" if hisob["odam"] == YUTISH else "kompyuter")
```
```scratch
event: ▶ bosilganda
variables: odam_ochko ni `0` ga tenglaş
variables: komp_ochko ni `0` ga tenglaş
control: ((odam_ochko) = `3`) yoki ((komp_ochko) = `3`) bōlgunça takrorlaş
  sensing: `toş, qayçi yoki qoḡoz?` deb sōraş va kutiş
  variables: komp ni (variantlar ning (`1` dan `3` gaça tasodifiy son)-elementi) ga tenglaş
  control: agar ((javob) = (komp)) bōlsa
    looks: `Durang!` ni `1` soniya de
  control: aks holda
    control: agar ((yengadi ning (variantlar dagi javob ning ōrni)-elementi) = (komp)) bōlsa
      variables: odam_ochko ni `1` ga ōzgartiriş
    control: aks holda
      variables: komp_ochko ni `1` ga ōzgartiriş
looks: (`Hisob: ` va odam_ochko va ` : ` va komp_ochko ni birlaştiriş) de
```
```cpp
#include <iostream>
#include <string>
#include <map>
#include <random>
using namespace std;

string golib(const string &odam, const string &komp, map<string, string> &yengadi) {
    if (odam == komp) return "durang";
    if (yengadi[odam] == komp) return "odam";
    return "kompyuter";
}

int main() {
    string variantlar[3] = {"toş", "qayçi", "qogoz"};
    map<string, string> yengadi = {{"toş", "qayçi"}, {"qayçi", "qogoz"}, {"qogoz", "toş"}};
    map<string, int> hisob = {{"odam", 0}, {"kompyuter", 0}, {"durang", 0}};
    mt19937 gen(random_device{}());
    uniform_int_distribution<int> tasodif(0, 2);

    string odam;
    while (hisob["odam"] < 3 && hisob["kompyuter"] < 3 && cin >> odam) {
        if (!yengadi.count(odam)) { cout << "Notōḡri variant" << endl; continue; }
        string komp = variantlar[tasodif(gen)];
        string natija = golib(odam, komp, yengadi);
        hisob[natija]++;
        cout << odam << " vs " << komp << " -> " << natija
             << " | " << hisob["odam"] << ":" << hisob["kompyuter"] << endl;
    }
}
```
:::

:::note Scratch va C++ da
Scratch’da luḡat yōq, şuning uçun ikkita parallel rōyxat işlatiladi: `variantlar` = [toş, qayçi, qoḡoz] va `yengadi` = [qayçi, qoḡoz, toş] — bir xil ōrindagi elementlar “kim kimni yengadi” juftini beradi (10.1-dars). C++ da `std::map` luḡat vazifasini, `mt19937` esa tasodifiy sonlar generatori vazifasini bajaradi.
:::

## Kodni batafsil tuşuntiriş

- `VARIANTLAR`, `QISQA`, `YENGADI`, `BELGI` — ōyin **ma’lumotlari** koddan ajratilgan. Masalan, “kaltakesak” va “Spok” variantlarini qōşiş uçun faqat şu luḡatlarni kengaytiriş kifoya.
- `tanlov_ol()` — `while True` içida tōḡri javob kelgunça sōraydi va tōḡri javobni `return` qiladi; `return` siklni ham, funksiyani ham tugatadi.
- `QISQA.get(javob, javob)` — `"t"` bōlsa `"toş"` ga aylantiradi, luḡatda bōlmasa javobning ōzini qoldiradi (10.1-darsdagi `get` ning standart qiymati).
- `golib()` — uçta `return` bilan uç holat. U **sof funksiya**: faqat argumentlarga qarab natija qaytaradi.
- `hisob[natija] += 1` — `golib()` qaytargan satr tōḡridan-tōḡri luḡat kaliti bōlib xizmat qiladi, şuning uçun `if` larsiz oçko qōşiladi.
- `{...}[natija]` — luḡatni yaratib, darhol kalit bōyiça qiymat oliş: uzun `if/elif` ōrniga xabar tanlaş.
- `while hisob["odam"] < YUTISH and hisob["kompyuter"] < YUTISH` — sikl kimdir 3 ga yetgunça davom etadi; duranglar hisobga ta’sir qilmaydi.

## Amaliy maşqlar

1. **Statistika.** Ōyin oxirida har bir variantni odam neça marta tanlaganini luḡatda sanab çiqaring va odamning “sevimli” tanlovini aniqlang. Durang, yutuq va maḡlubiyatlar foizini ham hisoblang.
2. **Aqlli kompyuter.** Kompyuter odamning **oldingi** tanlovini eslab qolsin va 50% ehtimol bilan uni yengadigan variantni tanlasin, qolgan hollarda — tasodifiy (`random.random() < 0.5`). 20 raund ōynab, kompyuter kuçliroq bōlganini tekşiring.
3. **Kaltakesak va Spok.** Ōyinni 5 variantga kengaytiring: toş, qayçi, qoḡoz, kaltakesak, Spok. Endi har bir variant **ikkita** variantni yengadi, şuning uçun `YENGADI` qiymatlari rōyxat bōladi va tekşiruv `kompyuter in YENGADI[odam]` kōrinişini oladi.

:::quiz
? `YENGADI = {"toş": "qayçi", "qayçi": "qoḡoz", "qoḡoz": "toş"}` bōlsa, odam “qoḡoz”, kompyuter “toş” tanlasa kim yutadi?
+ Odam
- Kompyuter
- Durang
- Xato
> `YENGADI["qoḡoz"] == "toş"` — qoḡoz toşni yengadi.
? `random.choice(["toş", "qayçi", "qoḡoz"])` har bir variantni qanday ehtimol bilan tanlaydi?
- Toş kōproq
+ Har birini 1/3 ehtimol bilan
- Har doim birinçisini
- Oldingi tanlovga qarab
> `choice` rōyxatdagi har bir elementni teng ehtimol bilan tanlaydi.
? `hisob = {"odam": 2}` bōlsa, `hisob["odam"] += 1` dan keyin `hisob["odam"]` nimaga teng?
- 2
+ 3
- 1
- `KeyError`
> Kalit mavjud, uning qiymati 1 ga oşiriladi: 2 + 1 = 3.
:::
