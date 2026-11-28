Multfilmlar aslida bir-biridan juda oz farq qiladigan rasmlar ketma-ketligi: soniyasiga 24 ta rasm almaşganda kōzimiz ularni **harakat** deb qabul qiladi. Kompyuter ōyinlarida esa qahramon siz bosgan **tugmaga qarab** yuradi. Bu darsda toşbaqani koordinatalar tekisligida harakatlantirib **animatsiya** yaratamiz va uni **klaviatura** bilan boşqaramiz — ya’ni birinçi oddiy ōyinni quramiz.

## Koordinatalar bōyiça harakat

### Toşbaqa ekrani — koordinatalar tekisligi

Toşbaqa oynasi matematika darsidagi koordinatalar tekisligiga ōxşaydi:

- markaz — `(0, 0)` nuqta, toşbaqa şu yerdan boşlaydi;
- `x` ōngga ortadi, çapga kamayadi (manfiy bōladi);
- `y` yuqoriga ortadi, pastga kamayadi.

| Buyruq | Vazifasi |
|---|---|
| `t.goto(x, y)` | `(x, y)` nuqtaga tōḡri çiziq bōylab boriş |
| `t.setx(x)` / `t.sety(y)` | Faqat bitta koordinatani ōzgartiriş |
| `t.xcor()` / `t.ycor()` | Hozirgi `x` / `y` ni biliş |
| `t.setheading(90)` | Yōnalişni belgilaş: 0 — ōng, 90 — yuqori, 180 — çap, 270 — past |
| `t.distance(x, y)` | Berilgan nuqtagaça masofa |

### Animatsiya qanday yaratiladi?

Animatsiya — **sikl içida kiçik qadamlar**: har qadamda obyekt biroz siljiydi, ekran yangilanadi va qisqa pauza qilinadi.

1. `turtle.tracer(0)` — avtomatik çizişni ōçiriş (miltillamaslik uçun).
2. Sikl içida: koordinatani ōzgartiriş → `turtle.update()` — ekranni yangilaş → `time.sleep(0.02)` — 20 ms kutiş.

**Tezlik (dx, dy)** — har bir qadamda `x` va `y` qançaga ōzgarişi. Tōp devorga urilganda tezlik işorasi teskarisiga ōzgaradi (`dx = -dx`) — tōp “qaytadi”.

:::tip Kadrlar soni
`time.sleep(0.02)` ≈ soniyasiga 50 kadr. Pauza kiçik bōlsa — harakat silliq va tez, katta bōlsa — sekin va “sakrab-sakrab”.
:::

## Tugmalar bosilganda hodisalar

### Hodisaga asoslangan dasturlaş

Şu paytgaça dasturlarimiz yuqoridan pastga ketma-ket bajarilardi. Ōyinlarda esa dastur **hodisani kutadi** (tugma bosilişi, siçqonça bosilişi) va hodisa yuz berganda tegişli funksiyani çaqiradi. Bunday funksiya **hodisa işlovçisi (handler)** deyiladi.

| Buyruq | Vazifasi |
|---|---|
| `ekran.listen()` | Klaviaturani “tinglaşni” yoqiş |
| `ekran.onkey(funksiya, "Up")` | `↑` qōyib yuborilganda `funksiya()` ni çaqiriş |
| `ekran.onkeypress(funksiya, "space")` | Probel bosilganda çaqiriş |
| `ekran.onclick(funksiya)` | Siçqonça bosilganda `funksiya(x, y)` ni çaqiriş |
| `ekran.ontimer(funksiya, 1000)` | 1000 ms dan keyin `funksiya()` ni çaqiriş |

Tugma nomlari: `"Up"`, `"Down"`, `"Left"`, `"Right"`, `"space"`, `"a"`, `"w"`, …

:::warning Funksiyani çaqirmang — nomini bering!
`ekran.onkey(yuqoriga, "Up")` — tōḡri: funksiya **nomi** beriladi, uni turtle keyinroq ōzi çaqiradi. `ekran.onkey(yuqoriga(), "Up")` — xato: funksiya darhol bir marta bajariladi va natijasi (`None`) beriladi.
:::

## Hayotiy misol: “Olmani ter” ōyini

Toşbaqa — savat, uni strelkalar bilan boşqaramiz. Ekranda tasodifiy joyda **olma** (qizil nuqta) paydo bōladi. Savat olmaga yaqinlaşsa (masofa < 20), **oçko** qōşiladi va olma yangi joyga kōçadi. Savat ekran çegarasidan çiqib ketmasligi kerak.

## Blok-sxema

```mermaid
flowchart TD
    A(["Boşlaş"]) --> B["ekran, savat, olma, ochko = 0"]
    B --> C["listen(), onkey(...) — strelkalarni ulaş"]
    C --> D{"tugma bosildimi?"}
    D -- "Yōq" --> D
    D -- "Ha" --> E["savatni 20 qadam siljitiş"]
    E --> F{"çegaradan çiqdimi?"}
    F -- "Ha" --> G["çegaraga qaytariş"]
    F -- "Yōq" --> H{"olmagacha masofa < 20 ?"}
    G --> H
    H -- "Ha" --> I["ochko += 1, olmani tasodifiy joyga kōçiriş"]
    H -- "Yōq" --> D
    I --> D
```

## Uç tilda kod

:::tabs
```python
import turtle
import random

ekran = turtle.Screen()
ekran.title("Olmani ter")
ekran.bgcolor("honeydew")

savat = turtle.Turtle("turtle")
savat.color("green")
savat.penup()

olma = turtle.Turtle("circle")
olma.color("red")
olma.penup()
olma.goto(100, 100)

yozuv = turtle.Turtle()
yozuv.hideturtle(); yozuv.penup(); yozuv.goto(-200, 200)
ochko = 0

def tekshir():
    global ochko
    x = max(-220, min(220, savat.xcor()))   # çegaradan çiqarmaslik
    y = max(-220, min(220, savat.ycor()))
    savat.goto(x, y)
    if savat.distance(olma) < 20:
        ochko += 1
        olma.goto(random.randint(-200, 200), random.randint(-200, 200))
        yozuv.clear()
        yozuv.write(f"Oçko: {ochko}", font=("Arial", 16, "bold"))

def yuqoriga():
    savat.setheading(90);  savat.forward(20); tekshir()
def pastga():
    savat.setheading(270); savat.forward(20); tekshir()
def chapga():
    savat.setheading(180); savat.forward(20); tekshir()
def onga():
    savat.setheading(0);   savat.forward(20); tekshir()

ekran.listen()
ekran.onkey(yuqoriga, "Up")
ekran.onkey(pastga, "Down")
ekran.onkey(chapga, "Left")
ekran.onkey(onga, "Right")
turtle.done()
```
```scratch
event: ▶ bosilganda
variables: oçko ni `0` ga tenglaş
motion: x: `0` y: `0` ga boriş
event: [yuqori strelka] tugmasi bosilganda
motion: y ni `20` ga ōzgartiriş
event: [past strelka] tugmasi bosilganda
motion: y ni `-20` ga ōzgartiriş
event: [ōng strelka] tugmasi bosilganda
motion: x ni `20` ga ōzgartiriş
control: agar (Olma ga tegyaptimi?) bōlsa
  variables: oçko ni `1` ga ōzgartiriş
```
```cpp
#include <iostream>
#include <cmath>
#include <cstdlib>
using namespace std;

// Konsol versiyasi: w/a/s/d + Enter bilan yuramiz, q — çiqiş.
int main() {
    int x = 0, y = 0, olmaX = 40, olmaY = 20, ochko = 0;
    char tugma;
    cout << "Savat (0,0). Olma (" << olmaX << "," << olmaY << ")" << endl;
    while (cin >> tugma && tugma != 'q') {
        if (tugma == 'w') y += 20;
        else if (tugma == 's') y -= 20;
        else if (tugma == 'a') x -= 20;
        else if (tugma == 'd') x += 20;
        if (hypot(x - olmaX, y - olmaY) < 20) {
            ochko++;
            olmaX = (rand() % 11 - 5) * 20;
            olmaY = (rand() % 11 - 5) * 20;
            cout << "Olma terildi! Oçko: " << ochko << endl;
        }
        cout << "Savat (" << x << "," << y << "), olma (" << olmaX << "," << olmaY << ")" << endl;
    }
}
```
:::

`turtle` oynasi brauzerda oçilmaydi, ammo animatsiyaning “miyasi” — koordinatalar va tezlik hisobi — bu yerda ham işlaydi. Mana devorlardan qaytayotgan tōpning matnli animatsiyasi:

```python-run
ENI, BOYI = 20, 6
x, y = 2, 1          # tōp koordinatasi
dx, dy = 1, 1        # tezlik: har kadrda qança siljiydi

for kadr in range(1, 9):
    print(f"Kadr {kadr}: x={x}, y={y}")
    for qator in range(BOYI):
        print("|" + "".join("●" if (ustun == x and qator == y) else " " for ustun in range(ENI)) + "|")
    x += dx
    y += dy
    if x <= 0 or x >= ENI - 1:   # çap/ōng devor
        dx = -dx
    if y <= 0 or y >= BOYI - 1:  # yuqori/past devor
        dy = -dy
```

:::note Scratch — hodisalar ustasi
Scratch butunlay hodisalarga qurilgan: sariq **Hodisalar** bōlimidagi “… tugmasi bosilganda” bloki Python’dagi `onkey()` ning aynan ōzi. Harakat uçun `x ni … ga ōzgartiriş`, tegişni tekşiriş uçun `… ga tegyaptimi?` bloki işlatiladi. C++ standart kutubxonasida klaviatura hodisalari yōq — ōyinlar uçun SFML, SDL yoki raylib kutubxonalari ulanadi; yuqoridagi konsol versiyasi esa `cin` orqali işlaydi.
:::

## Kodni batafsil tuşuntiriş

- `turtle.Turtle("turtle")` va `turtle.Turtle("circle")` — ikkita alohida toşbaqa: biri savat, biri olma. Har bir toşbaqa ōz koordinatasi va rangiga ega obyekt.
- `penup()` — savat va olma yurganda iz qoldirmasligi kerak.
- `yuqoriga()`, `pastga()`, … — **hodisa işlovçilari**. Har biri yōnalişni `setheading` bilan belgilab, 20 qadam yuradi va `tekshir()` ni çaqiradi.
- `max(-220, min(220, savat.xcor()))` — qiymatni `[-220, 220]` oraliḡida “qisib” qōyiş: savat çegaradan çiqsa, çegaraga qaytariladi.
- `savat.distance(olma) < 20` — ikki obyekt orasidagi masofa orqali **tōqnaşuvni** aniqlaş.
- `global oçko` — `ochko` funksiyadan taşqarida yaratilgan; uni funksiya içida ōzgartiriş uçun `global` deb e’lon qiliş kerak (aks holda Python yangi lokal ōzgaruvçi deb ōylaydi).
- `ekran.listen()` + `onkey(...)` — dastur endi tugmalarni kutadi. `turtle.done()` oynani oçiq qoldiradi va hodisalarni qayta işlaşni davom ettiradi.
- Matnli animatsiyada `dx = -dx` — devorga yetganda yōnaliş teskarisiga ōzgaradi; real ōyinlardagi tōp fizikasi ham aynan şu ḡoyaga asoslanadi.

## Amaliy maşqlar

1. **Çizuvçi robot.** Strelkalar bilan boşqariladigan toşbaqa yarating, lekin `pendown()` holatida — u yurgan joyida çiziq qolsin. `"space"` tugmasi qalamni kōtarib/tuşirsin, `"c"` tugmasi ekranni tozalasin (`t.clear()`), `"r"` — rangni tasodifiy ōzgartirsin.
2. **Qaytuvçi tōp.** `tracer(0)`, `update()` va `time.sleep()` yordamida tōrt devordan qaytadigan tōp animatsiyasini yarating. Har safar devorga urilganda tōp rangi `random.choice` bilan ōzgarsin va urilişlar soni hisoblansin.
3. **“Olmani ter” ni yaxşilaş.** Ōyinga 30 soniyalik taymer qōşing (`ekran.ontimer`), vaqt tugaganda yakuniy oçkoni çiqaring. Bonus: har 5 oçkodan keyin olma kiçrayib, savat tezroq yursin.

:::quiz
? Toşbaqa ekranida `t.goto(0, -100)` toşbaqani qayerga olib boradi?
- Markazdan 100 qadam ōngga
- Markazdan 100 qadam yuqoriga
+ Markazdan 100 qadam pastga
- Çap yuqori burçakka
> `x = 0` — markaz bōylab, `y = -100` — markazdan pastga.
? `ekran.onkey(sakra, "space")` qatorida nima uçun `sakra` dan keyin qavs `()` yozilmaydi?
+ Funksiyaning nomi beriladi, uni turtle probel bosilganda ōzi çaqiradi
- Qavs yoziş ixtiyoriy
- Çunki `sakra` ōzgaruvçi
- Xato, qavs yozilişi şart
> `sakra()` yozilsa, funksiya darhol bajariladi va uning natijasi (`None`) uzatiladi.
? Tōp ōng devorga urilganda uning `dx` tezligi bilan nima qilinadi?
- `dx = 0`
- `dx = dx + 1`
+ `dx = -dx`
- `dx = dy`
> Işorani teskarisiga ōzgartiriş tōpni qarama-qarşi yōnalişda harakatlantiradi — u “qaytadi”.
:::
