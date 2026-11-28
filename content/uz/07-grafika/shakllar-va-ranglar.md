Rassom avval qalam bilan şaklning çiziḡini çizadi, sōng uni bōyoq bilan tōldiradi va kerak bōlsa, çiziqni qalinroq qiladi. Toşbaqa ham xuddi şunday qila oladi! 7.1-darsda toşbaqa bilan kvadrat va kōpburçak çizdik. Endi **istalgan kōpburçak va aylanani** çizişni, ularni **rangli bōyaşni** va **qalam qalinligini** boşqarişni ōrganamiz.

## Kōpburçaklar va aylanalar

### Muntazam kōpburçak formulasi

Toşbaqa kōpburçakni aylanib çiqib, boşlanḡiç yōnalişiga qaytişi uçun jami **360°** ga burilişi kerak. Şuning uçun:

- `n` burçakli şaklda har bir **taşqi buriliş** = `360 / n` gradus;
- har bir **içki burçak** = `180 − 360 / n` gradus.

| Şakl | n | Buriliş `360/n` | Içki burçak |
|---|---|---|---|
| Uçburçak | 3 | 120° | 60° |
| Kvadrat | 4 | 90° | 90° |
| Beşburçak | 5 | 72° | 108° |
| Oltiburçak | 6 | 60° | 120° |
| Ōnburçak | 10 | 36° | 144° |

Tomonlar sonini ōzgartirib, toşbaqani kuzating:

::: widget polygon-turtle

### Aylana va yoy: `circle()`

| Buyruq | Nima çizadi |
|---|---|
| `t.circle(50)` | Radiusi 50 bōlgan aylana (toşbaqaning **çap** tomonida) |
| `t.circle(-50)` | Xuddi şunday, lekin **ōng** tomonda |
| `t.circle(50, 180)` | Yarim aylana (180° yoy) |
| `t.circle(50, steps=6)` | Aylanaga içki çizilgan oltiburçak |
| `t.dot(20, "red")` | Diametri 20 bōlgan tōldirilgan nuqta |

:::note Aylana — bu kōpburçak
Kompyuter aylanani juda kōp kiçik tomonli kōpburçak sifatida çizadi. `circle(50, steps=6)` buni oçiq kōrsatadi: `steps` qança katta bōlsa, şakl şunça “yumaloq”.
:::

## Şakl içini bōyaş va qalam qalinligi

### Ranglar

| Buyruq | Vazifasi |
|---|---|
| `t.pencolor("blue")` | Çiziq (qalam) rangi |
| `t.fillcolor("yellow")` | Içini bōyaş rangi |
| `t.color("blue", "yellow")` | Ikkalasini birdaniga: qalam, bōyoq |
| `turtle.bgcolor("lightblue")` | Ekran fon rangi |

Ranglarni nom bilan (`"red"`, `"orange"`, `"purple"`), HEX kod bilan (`"#4f46e5"`) yoki RGB bilan beriş mumkin.

### Içini bōyaş: `begin_fill()` / `end_fill()`

1. `t.begin_fill()` — “şu yerdan boşlab çizilgan şaklni eslab qol”.
2. Şaklni çizing (u yopiq bōlişi kerak).
3. `t.end_fill()` — şakl içini `fillcolor` bilan bōyaydi.

### Qalam qalinligi va tezlik

| Buyruq | Vazifasi |
|---|---|
| `t.pensize(5)` | Çiziq qalinligi 5 piksel (standart 1) |
| `t.speed(0)` | Eng tez çiziş (1 — sekin, 10 — tez, 0 — darhol) |
| `t.penup()` / `t.pendown()` | Çizmasdan kōçiş / yana çiziş |
| `t.goto(x, y)` | Berilgan koordinataga boriş |
| `t.hideturtle()` | Toşbaqa belgisini yaşiriş |

:::warning Şakl yopiq bōlmasa
`end_fill()` boşlanḡiç va oxirgi nuqtani tōḡri çiziq bilan ulab bōyaydi. Şakl yopilmagan bōlsa, bōyalgan qism kutilganidan boşqaça çiqadi.
:::

## Hayotiy misol: rangli uyça

Bolalar rasmi kabi uyça çizamiz: **sariq kvadrat** — devor, **qizil uçburçak** — tom, **kōk kvadrat** — deraza va **sariq quyoş** (aylana). Har bir qism uçun bitta universal funksiya — `kopburchak(n, uzunlik, rang)` işlatiladi.

## Blok-sxema

```mermaid
flowchart TD
    A(["kopburchak(n, uzunlik, rang)"]) --> B["fillcolor(rang), begin_fill()"]
    B --> C["i = 0"]
    C --> D{"i < n ?"}
    D -- "Ha" --> E["forward(uzunlik)"]
    E --> F["left(360 / n)"]
    F --> G["i = i + 1"]
    G --> D
    D -- "Yōq" --> H["end_fill() — içi bōyaladi"]
    H --> Z(["Tugaş"])
```

## Uç tilda kod

:::tabs
```python
import turtle

t = turtle.Turtle()
t.speed(0)
t.pensize(3)
turtle.bgcolor("lightblue")

def kopburchak(n, uzunlik, rang):
    t.fillcolor(rang)
    t.begin_fill()
    for _ in range(n):
        t.forward(uzunlik)
        t.left(360 / n)
    t.end_fill()

def borish(x, y):
    t.penup()
    t.goto(x, y)
    t.pendown()

borish(-100, -100); kopburchak(4, 200, "gold")      # devor
borish(-100, 100);  kopburchak(3, 200, "red")       # tom
borish(-30, -20);   kopburchak(4, 60, "royalblue")  # deraza
borish(180, 150)
t.color("orange", "yellow")
t.begin_fill(); t.circle(40); t.end_fill()          # quyoş

t.hideturtle()
turtle.done()
```
```scratch
event: ▶ bosilganda
pen: hammasini tozalaş
pen: qalam ōlçamini `3` ga tenglaş
pen: qalam rangini `qizil` ga tenglaş
motion: x: `-100` y: `100` ga boriş
pen: qalamni tuşiriş
control: `3` marta takrorlaş
  motion: `200` qadam yuriş
  motion: ↺ (`360` / `3`) gradusga buriliş
pen: qalamni kōtariş
pen: qalam rangini `kōk` ga tenglaş
motion: x: `-30` y: `-20` ga boriş
pen: qalamni tuşiriş
control: `4` marta takrorlaş
  motion: `60` qadam yuriş
  motion: ↺ `90` gradusga buriliş
```
```cpp
#include <iostream>
#include <cmath>
using namespace std;

// C++ standart kutubxonasida grafika yōq (SFML, raylib kabi kutubxonalar kerak).
// Şuning uçun toşbaqa bosib ōtadigan çōqqilar koordinatasini hisoblaymiz.
void kopburchak(int n, double uzunlik) {
    double x = 0, y = 0, burchak = 0;
    const double PI = acos(-1.0);
    cout << n << " burçakli şakl çōqqilari:" << endl;
    for (int i = 0; i < n; i++) {
        cout << "  (" << round(x) << ", " << round(y) << ")" << endl;
        x += uzunlik * cos(burchak * PI / 180);
        y += uzunlik * sin(burchak * PI / 180);
        burchak += 360.0 / n;
    }
}

int main() {
    kopburchak(3, 200);
    kopburchak(4, 60);
}
```
:::

`turtle` brauzerda işlamaydi (7.1-darsga qarang), lekin toşbaqa **qayerdan yurişini** şu yerda hisoblab kōrişimiz mumkin:

```python-run
import math

def chuqqilar(n, uzunlik):
    x, y, burchak = 0, 0, 0
    nuqtalar = []
    for _ in range(n):
        nuqtalar.append((round(x), round(y)))
        x += uzunlik * math.cos(math.radians(burchak))
        y += uzunlik * math.sin(math.radians(burchak))
        burchak += 360 / n
    return nuqtalar

for n in (3, 4, 6):
    print(f"{n} burçak, buriliş {360 / n:.0f}°:", chuqqilar(n, 100))
```

:::note Scratch’da bōyaş yōq
Scratch’ning **Qalam** kengaytmasida rang, ōlçam va çiziq bor, lekin “içini bōyaş” buyruḡi yōq. Içi tōlgan şakl uçun qalinligi katta qalam bilan içkarida kōp çiziq çiziladi yoki tayyor kostyum (rasm) işlatiladi.
:::

## Kodni batafsil tuşuntiriş

- `kopburchak(n, uzunlik, rang)` — 6-bobdagi funksiyalar bilimining amaliy qōllanişi: bitta funksiya devor, tom va derazani çizadi, faqat argumentlar farq qiladi.
- `t.fillcolor(rang)` va `begin_fill()` sikldan **oldin**, `end_fill()` esa sikldan **keyin** turadi — bōyaş şakl tōliq çizilgandan sōng bajariladi.
- `left(360 / n)` — muntazam kōpburçak formulasi; uçburçak uçun 120°, kvadrat uçun 90°.
- `borish(x, y)` — yordamçi funksiya: qalamni kōtarib, kerakli nuqtaga kōçib, yana tuşiradi. Usiz şakllar orasida ortiqça çiziqlar qolardi.
- Bir qatorda `;` bilan ikki buyruq yozildi — Python’da bunga ruxsat bor, lekin faqat qisqa, boḡliq buyruqlar uçun işlating.
- `t.color("orange", "yellow")` — quyoşning çiziḡi tōq sariq, içi sariq.
- Hisoblaş kodidagi `math.cos` / `math.sin` toşbaqa har bir qadamda qaysi yōnalişda qança siljişini topadi — turtle kutubxonasi içida aynan şu hisob bajariladi.

## Amaliy maşqlar

1. **Svetofor.** Qora tōḡri tōrtburçak içiga uçta bōyalgan aylana çizing: qizil, sariq va yaşil. `penup()`/`goto()` bilan aylanalarni bir-birining ostiga joylaştiring.
2. **Kamalak kōpburçaklar.** `ranglar = ["red", "orange", "yellow", "green", "blue", "purple"]` rōyxatidan foydalanib, uçburçakdan sakkizburçakkaça bōlgan şakllarni har birini boşqa rangda va `pensize` ni har safar 1 ga oşirib çizing.
3. **Yarim oy va yulduzlar.** `circle(r, 180)` va `dot()` yordamida tungi osmon çizing: tōq kōk fon (`bgcolor`), sariq yarim oy va `random` yordamida tasodifiy joylarga 20 ta oq nuqta-yulduz.

:::quiz
? Muntazam beşburçak çizişda toşbaqa har safar neça gradusga burilişi kerak?
- 108°
+ 72°
- 60°
- 90°
> Taşqi buriliş `360 / 5 = 72°`. 108° — bu içki burçak.
? Şakl içini bōyaş uçun buyruqlar qanday tartibda yoziladi?
+ `fillcolor` → `begin_fill()` → şaklni çiziş → `end_fill()`
- şaklni çiziş → `begin_fill()` → `end_fill()`
- `end_fill()` → şaklni çiziş → `begin_fill()`
- `begin_fill()` → `end_fill()` → şaklni çiziş
> `begin_fill()` şaklni “eslay” boşlaydi, `end_fill()` esa çizilgan şaklni bōyaydi.
? `t.pensize(10)` nima qiladi?
- Toşbaqani 10 marta kattalaştiradi
+ Çiziq qalinligini 10 piksel qiladi
- 10 qadam yuradi
- Tezlikni 10 ga tenglaydi
> `pensize` qalam (çiziq) qalinligini belgilaydi.
:::
