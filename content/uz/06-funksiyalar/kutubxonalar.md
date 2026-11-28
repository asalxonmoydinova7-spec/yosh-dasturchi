Uy qurayotgan usta ḡişt, mix va bolḡani ōzi yasamaydi — ularni dōkondan tayyor holda oladi. Dasturçilar ham har bir funksiyani noldan yozmaydi: Python bilan birga **standart kutubxona** keladi — minglab tayyor funksiyalar tōplami. Bu darsda eng foydali ikkitasi bilan tanişamiz: tasodifiy sonlar uçun **`random`** va matematik hisoblar uçun **`math`**.

## Tasodifiy sonlar: random moduli

**Modul** — tayyor funksiyalar saqlanadigan fayl. Uni işlatiş uçun avval **`import`** qilinadi:

```python
import random              # butun modulni ulaş
from random import randint # faqat bitta funksiyani ulaş
import random as r         # qisqa nom bilan ulaş
```

`import random` dan keyin funksiyalar modul nomi orqali çaqiriladi: `random.randint(1, 6)`.

| Funksiya | Nima qiladi | Misol | Natija (masalan) |
|---|---|---|---|
| `random.randint(a, b)` | `a` dan `b` gaça butun son (**ikkalasi ham kiradi**) | `randint(1, 6)` | `4` |
| `random.random()` | 0 dan 1 gaça kasr son | `random()` | `0.7316…` |
| `random.uniform(a, b)` | `a` dan `b` gaça kasr son | `uniform(1, 2)` | `1.42…` |
| `random.choice(royxat)` | Rōyxatdan bitta tasodifiy element | `choice(["toş", "qayçi"])` | `"qayçi"` |
| `random.shuffle(royxat)` | Rōyxatni aralaştiradi (joyida) | `shuffle(kartalar)` | — |
| `random.sample(royxat, k)` | Takrorlanmaydigan `k` ta element | `sample(range(1, 50), 6)` | `[7, 31, 2, …]` |

:::note Kompyuter qanday “tasodif” yaratadi?
Kompyuter aslida tasodifiy iş qila olmaydi — u murakkab formula bilan **psevdotasodifiy** sonlar ketma-ketligini hosil qiladi. Ketma-ketlik boşlanḡiç son (**seed**) ga boḡliq: `random.seed(42)` qilsangiz, har safar bir xil “tasodifiy” sonlar çiqadi. Bu xatolarni qidirişda juda qulay.
:::

## Matematik funksiyalar: math moduli

| Funksiya / ōzgarmas | Nima qiladi | Misol | Natija |
|---|---|---|---|
| `math.sqrt(x)` | Kvadrat ildiz | `sqrt(16)` | `4.0` |
| `math.pow(x, y)` | Daraja (`x ** y` kabi) | `pow(2, 10)` | `1024.0` |
| `math.pi` | π soni | `pi` | `3.14159…` |
| `math.ceil(x)` | Yuqoriga yaxlitlaş | `ceil(4.1)` | `5` |
| `math.floor(x)` | Pastga yaxlitlaş | `floor(4.9)` | `4` |
| `math.gcd(a, b)` | Eng katta umumiy bōluvçi (EKUB) | `gcd(12, 18)` | `6` |
| `math.factorial(n)` | Faktorial `n!` | `factorial(5)` | `120` |
| `math.sin(x)`, `math.cos(x)` | Trigonometriya (radianda) | `cos(0)` | `1.0` |
| `math.radians(g)` | Gradusni radianga aylantiradi | `radians(180)` | `3.14159…` |

Bundan taşqari, import qilinmaydigan **içki funksiyalar** ham bor: `abs()`, `round()`, `min()`, `max()`, `sum()`.

```python-run
import math

r = 5
print("Aylana yuzi:", round(math.pi * r ** 2, 2))
print("Gipotenuza (3, 4):", math.sqrt(3 ** 2 + 4 ** 2))
print("25 ōquvçiga 4 kişilik parta:", math.ceil(25 / 4), "ta")
print("EKUB(48, 36) =", math.gcd(48, 36))
print("5! =", math.factorial(5))
```

:::warning Fayl nomiga e’tibor bering
Ōz faylingizni `random.py` yoki `math.py` deb nomlamang! Şunda `import random` Python’ning modulini emas, sizning faylingizni ulaydi va `randint` topilmaydi degan xato çiqadi.
:::

## Hayotiy misol: zar ōyini statistikasi

Stol ōyinida ikkita zar taşlanadi. Qaysi yiḡindi eng kōp tuşadi: 2, 7 yoki 12? Buni 1000 marta zar taşlab, **tajriba** bilan tekşiramiz: `random` zarlarni “taşlaydi”, `math` esa natijani foizda hisoblaşga va taqqoslaşga yordam beradi.

## Blok-sxema

```mermaid
flowchart TD
    A(["Boşlaş"]) --> B["import random, sanoq = {}"]
    B --> C["i = 1"]
    C --> D{"i <= 1000 ?"}
    D -- "Ha" --> E["z1 = randint(1, 6), z2 = randint(1, 6)"]
    E --> F["sanoq[z1 + z2] += 1"]
    F --> G["i = i + 1"]
    G --> D
    D -- "Yōq" --> H[/"har bir yiḡindi foizini çiqariş"/]
    H --> I[/"eng kōp tuşgan yiḡindi"/]
    I --> Z(["Tugaş"])
```

## Uç tilda kod

:::tabs
```python-run
import random
import math

TASHLASH = 1000
sanoq = {yigindi: 0 for yigindi in range(2, 13)}

for _ in range(TASHLASH):
    z1 = random.randint(1, 6)
    z2 = random.randint(1, 6)
    sanoq[z1 + z2] += 1

for yigindi, soni in sanoq.items():
    foiz = soni / TASHLASH * 100
    print(f"{yigindi:2}: {'█' * math.ceil(foiz)} {foiz:.1f}%")

eng_kop = max(sanoq, key=sanoq.get)
print("Eng kōp tuşgan yiḡindi:", eng_kop)
print("Bugungi omadli ōyinçi:", random.choice(["Ali", "Laylo", "Sardor"]))
```
```scratch
event: ▶ bosilganda
variables: yettilar ni `0` ga tenglaş
control: `1000` marta takrorlaş
  variables: z1 ni (`1` dan `6` gaça tasodifiy son) ga tenglaş
  variables: z2 ni (`1` dan `6` gaça tasodifiy son) ga tenglaş
  control: agar ((z1) + (z2) = `7`) bōlsa
    variables: yettilar ni `1` ga ōzgartiriş
looks: (`7 tuşdi: ` va yettilar ni birlaştiriş) de
looks: (`Ildiz: ` va (yettilar ning kvadrat ildizi) ni birlaştiriş) de
```
```cpp
#include <iostream>
#include <random>
#include <cmath>
using namespace std;

int main() {
    random_device rd;
    mt19937 gen(rd());                          // tasodifiy sonlar generatori
    uniform_int_distribution<int> zar(1, 6);    // 1..6 oraliq

    int sanoq[13] = {0};
    for (int i = 0; i < 1000; i++) {
        sanoq[zar(gen) + zar(gen)]++;
    }
    for (int s = 2; s <= 12; s++) {
        cout << s << ": " << sanoq[s] / 10.0 << "%" << endl;
    }
    cout << "sqrt(16) = " << sqrt(16) << ", pi = " << acos(-1.0) << endl;
}
```
:::

:::note Boşqa tillarda kutubxonalar
Scratch’da tasodifiy son **Operatorlar** bōlimidagi “`1` dan `10` gaça tasodifiy son” bloki bilan olinadi, `kvadrat ildiz`, `abs`, `sin` esa “… ning …” blokida. C++ da `#include <cmath>` (matematika) va `#include <random>` (tasodifiy sonlar) ulanadi — bu Python’dagi `import` ning ōxşaşi.
:::

## Kodni batafsil tuşuntiriş

- `TASHLASH = 1000` — katta harflar bilan yozilgan nom **ōzgarmas (konstanta)** ekanini bildiradi. Taşlaşlar sonini bitta joyda ōzgartiriş kifoya.
- `{yigindi: 0 for yigindi in range(2, 13)}` — luḡat generatori: 2 dan 12 gaça har bir yiḡindi uçun `0` qiymatli kalit.
- `for _ in range(TASHLASH):` — `_` “bu ōzgaruvçi bizga kerak emas” degani; faqat 1000 marta takrorlaş muhim.
- `random.randint(1, 6)` — zar: 1 ham, 6 ham tuşişi mumkin. (`range(1, 6)` dan farqli ravişda oxirgi son **kiradi**!)
- `math.ceil(foiz)` — diagrammadagi tōrtburçaklar sonini yuqoriga yaxlitlaydi, şunda 0.5% ham bitta belgi bilan kōrinadi.
- Natija: 7 eng kōp tuşadi (≈16.7%), çunki uni 6 xil usulda oliş mumkin (1+6, 2+5, 3+4, …), 2 va 12 ni esa faqat bittadan. Har safar işga tuşirganda sonlar biroz farq qiladi — bu tasodif!

## Amaliy maşqlar

1. **Parol generatori.** `random.choice` yordamida harflar, raqamlar va belgilardan iborat `uzunlik` belgili parol yaratadigan `parol(uzunlik=8)` funksiyasini yozing. Natijani `return` qiling va 3 ta parol çiqaring.
2. **Geometriya yordamçisi.** `math` yordamida quyidagi funksiyalarni yozing: `aylana_uzunligi(r)`, `uchburchak_yuzi(a, b, c)` (Geron formulasi: `p = (a+b+c)/2`, `S = √(p(p−a)(p−b)(p−c))`) va `masofa(x1, y1, x2, y2)`. Har birini misol bilan tekşiring.
3. **Navbatçilar jadvali.** 10 ōquvçi ismidan rōyxat tuzing. `random.shuffle` bilan aralaştirib, hafta kunlariga (5 kun) har kuni 2 tadan navbatçi taqsimlang. `random.seed(1)` qōşib, natija har safar bir xil bōlişini tekşiring.

:::quiz
? `random.randint(1, 3)` qaysi qiymatlarni qaytarişi mumkin?
- Faqat 1 va 2
+ 1, 2 yoki 3
- 0, 1, 2 yoki 3
- Istalgan kasr son
> `randint(a, b)` da ikkala çegara ham kiradi.
? `math.ceil(7.2)` nimaga teng?
- 7
+ 8
- 7.0
- 7.2
> `ceil` har doim yuqoriga yaxlitlaydi; pastga yaxlitlaş uçun `floor` işlatiladi.
? `import math` dan keyin kvadrat ildiz qanday olinadi?
- `sqrt(25)`
+ `math.sqrt(25)`
- `math.root(25)`
- `25.sqrt()`
> `import math` qilinganda funksiyalar modul nomi orqali çaqiriladi: `math.sqrt()`.
:::
