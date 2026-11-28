Samarqanddagi Registon maydoni peştoqlariga qarang: u yerdagi naqşlar bitta kiçik bezakning **kōp marta takrorlanişi va burilişi**dan hosil bōlgan. Tabiatda ham şunday: paporotnik bargining har bir bōlagi butun bargga ōxşaydi, qor parçasining şoxçalarida yana kiçik şoxçalar bor. Bunday “ōziga ōxşaş” şakllar **fraktallar** deyiladi. Bu darsda sikl, içma-iç sikl va funksiyalar yordamida spiral naqşlar, yulduzlar va fraktallar çizamiz.

## Takrorlanuvçi spiral naqşlar

### Spiral siri: har qadamda biroz ōzgartiriş

Kvadrat çizişda toşbaqa har safar bir xil yuradi. Agar har qadamda **uzunlikni biroz oşirsak**, çiziq taşqariga “ōralib” çiqadi — spiral hosil bōladi:

```python
for i in range(100):
    t.forward(i * 2)   # uzunlik har safar 2 ga oşadi
    t.left(90)         # kvadrat spiral
```

Buriliş burçagini ōzgartirib, turli spirallar olinadi:

| Buriliş | Natija |
|---|---|
| `90°` | Kvadrat spiral |
| `120°` | Uçburçak spiral |
| `91°` yoki `89°` | Asta-sekin buraladigan “aylanuvçi” kvadrat spiral |
| `144°` | Yulduzsimon spiral |
| `59°` | Oltiburçakka yaqin, burama spiral |

### Şaklni burab takrorlaş (rozetka)

Ikkinçi usul: bitta şaklni çizib, toşbaqani bir oz burib, yana çiziş. Agar burilişlar yiḡindisi 360° bōlsa, simmetrik gul hosil bōladi: **36 marta × 10° = 360°**.

```python
for i in range(36):
    for _ in range(4):        # içki sikl — bitta kvadrat
        t.forward(100)
        t.left(90)
    t.left(10)                # taşqi sikl — biroz buriliş
```

:::tip Ranglar bilan jonlantiriş
`ranglar = ["red", "orange", "yellow", "green", "blue", "purple"]` rōyxatidan `t.pencolor(ranglar[i % 6])` deb rang tanlasangiz, har bir qadam boşqa rangda çiziladi — `%` rōyxat indeksini aylantiradi (5.3-darsni eslang).
:::

## Yulduz va murakkab bezaklar

### Yulduz formulasi

Beş qirrali yulduz çiziş uçun toşbaqa **144°** ga buriladi. Nega? Toşbaqa yulduzni çizib bōlgunça **ikki marta** tōliq aylanadi: `5 × 144° = 720° = 2 × 360°`. Umumiy qoida: `n` qirrali yulduz uçun buriliş `180 − 180 / n`.

| Qirralar | Buriliş | Tekşiruv |
|---|---|---|
| 5 | 144° | 5 × 144 = 720 |
| 7 | ≈154.3° | 7 × 154.3 ≈ 1080 |
| 9 | 160° | 9 × 160 = 1440 |

### Fraktal: ōzini çaqiradigan funksiya

Fraktal çiziş uçun **rekursiya** işlatiladi — funksiya ōz içida **ōzini** çaqiradi. Masalan, daraxt: “şox çiz, uning uçidan ikkita **kiçikroq daraxt** çiz”. Har bir kiçik daraxt ham xuddi şu qoida bilan çiziladi.

Rekursiya çeksiz davom etmasligi uçun **tōxtaş şarti** şart: şox juda kiçik bōlsa (`uzunlik < 10`), funksiya heç narsa çizmasdan qaytadi.

:::warning Tōxtaş şarti bōlmasa
Rekursiv funksiya tōxtaş şartisiz ōzini çeksiz çaqiradi va Python `RecursionError: maximum recursion depth exceeded` xatosini beradi. Har bir rekursiv çaqiruvda masala **kiçrayişi** kerak (bizda — şox uzunligi).
:::

## Hayotiy misol: bayram otkritkasi

Navrōz otkritkasi uçun bezak çizamiz: markazda rangli **spiral-gul**, burçaklarda **yulduzlar** va pastda şoxlanuvçi **fraktal daraxt**. Uçta alohida funksiya — `gul()`, `yulduz()`, `daraxt()` — otkritkani bōlaklarga ajratadi.

## Blok-sxema

Fraktal daraxt funksiyasining işlaş tartibi:

```mermaid
flowchart TD
    A(["daraxt(uzunlik)"]) --> B{"uzunlik < 10 ?"}
    B -- "Ha" --> Z(["return — tōxtaş"])
    B -- "Yōq" --> C["forward(uzunlik) — şox"]
    C --> D["left(30)"]
    D --> E["daraxt(uzunlik * 0.7) — çap kiçik daraxt"]
    E --> F["right(60)"]
    F --> G["daraxt(uzunlik * 0.7) — ōng kiçik daraxt"]
    G --> H["left(30), backward(uzunlik) — joyiga qaytiş"]
    H --> Z2(["Tugaş"])
```

## Uç tilda kod

:::tabs
```python
import turtle

t = turtle.Turtle()
t.speed(0)
turtle.bgcolor("black")
ranglar = ["red", "orange", "yellow", "green", "cyan", "purple"]

def gul():
    for i in range(36):
        t.pencolor(ranglar[i % 6])
        for _ in range(4):
            t.forward(80)
            t.left(90)
        t.left(10)

def yulduz(uzunlik, rang):
    t.color(rang, rang)
    t.begin_fill()
    for _ in range(5):
        t.forward(uzunlik)
        t.right(144)
    t.end_fill()

def daraxt(uzunlik):
    if uzunlik < 10:          # tōxtaş şarti
        return
    t.forward(uzunlik)
    t.left(30)
    daraxt(uzunlik * 0.7)     # rekursiya: çap şox
    t.right(60)
    daraxt(uzunlik * 0.7)     # rekursiya: ōng şox
    t.left(30)
    t.backward(uzunlik)

gul()
t.penup(); t.goto(-250, 180); t.pendown(); yulduz(60, "gold")
t.penup(); t.goto(0, -300); t.setheading(90); t.pendown()
t.pencolor("lime"); daraxt(90)
turtle.done()
```
```scratch
event: ▶ bosilganda
pen: hammasini tozalaş
pen: qalamni tuşiriş
variables: uzunlik ni `2` ga tenglaş
control: `100` marta takrorlaş
  pen: qalam rangini `5` ga ōzgartiriş
  motion: (uzunlik) qadam yuriş
  motion: ↺ `91` gradusga buriliş
  variables: uzunlik ni `2` ga ōzgartiriş
```
```cpp
#include <iostream>
#include <string>
using namespace std;

// Grafika ōrniga: fraktal daraxt şoxlarini matn kōrinişida çiqaramiz.
// Har bir çaqiruv ōzini ikki marta kiçikroq uzunlik bilan çaqiradi.
void daraxt(double uzunlik, int chuqurlik) {
    if (uzunlik < 10) return;                           // tōxtaş şarti
    cout << string(chuqurlik * 2, ' ') << "şox " << (int)uzunlik << endl;
    daraxt(uzunlik * 0.7, chuqurlik + 1);               // çap
    daraxt(uzunlik * 0.7, chuqurlik + 1);               // ōng
}

int main() {
    // Kvadrat spiral tomonlari: 2, 4, 6, ...
    for (int i = 1; i <= 10; i++) cout << i * 2 << " ";
    cout << endl;
    daraxt(40, 0);
}
```
:::

Toşbaqasiz ham fraktalni kōriş mumkin — mana Serpinskiy uçburçagi, faqat sikllar va matn bilan çizilgan:

```python-run
n = 16
for y in range(n - 1, -1, -1):
    qator = " " * y
    for x in range(n - y):
        # x va y ning ikkilik yozuvida umumiy 1 bōlmasa — uçburçak
        qator += "▲ " if (x & y) == 0 else "  "
    print(qator)

def shoxlar(uzunlik):
    if uzunlik < 10:
        return 0
    return 1 + shoxlar(uzunlik * 0.7) + shoxlar(uzunlik * 0.7)

print("90 uzunlikdagi daraxtdagi şoxlar soni:", shoxlar(90))
```

:::note Scratch’da rekursiya
Scratch’da ham rekursiya mumkin: “Mening bloklarim”da yaratilgan blok ōz içida ōzini çaqira oladi. Buning uçun blok yaratişda “ekranni yangilamasdan bajariş” belgisini qōyiş çizişni tezlaştiradi. Scratch kodida `91°` buriliş spiralni asta-sekin buradi, `qalam rangini 5 ga ōzgartiriş` esa har qadamda rangni almaştiradi.
:::

## Kodni batafsil tuşuntiriş

- `gul()` — içma-iç sikl (4.3-dars): içki sikl bitta kvadrat çizadi, taşqi sikl uni 36 marta 10° dan burab takrorlaydi.
- `ranglar[i % 6]` — `i` 0 dan 35 gaça ōsadi, `% 6` esa uni 0–5 oraliqda “aylantiradi”, şuning uçun ranglar navbatma-navbat takrorlanadi.
- `yulduz()` — `right(144)` beş marta: toşbaqa ikki aylanib, beş qirrali yulduz çizadi; `begin_fill`/`end_fill` uni bōyaydi.
- `daraxt()` — rekursiv funksiya. `if uzunlik < 10: return` — **tōxtaş şarti**. Har bir çaqiruvda uzunlik `0.7` ga kōpaytiriladi, ya’ni kiçrayadi, şuning uçun rekursiya albatta tugaydi.
- `t.left(30)` → çap daraxt → `t.right(60)` → ōng daraxt → `t.left(30)` — toşbaqa avval çapga 30°, keyin ōngga 60° (ya’ni boşlanḡiçdan ōngga 30°) buriladi va oxirida dastlabki yōnalişga qaytadi.
- `t.backward(uzunlik)` — har bir daraxt çizib bōlingaç, toşbaqa şox boşiga qaytadi. Bu muhim: aks holda keyingi şox notōḡri joydan boşlanadi.
- `shoxlar()` funksiyasi daraxtni çizmasdan, şoxlar sonini sanaydi — rekursiya natijalari `return` orqali yiḡiladi (6.3-dars).

## Amaliy maşqlar

1. **Spiral laboratoriyasi.** `spiral(burchak, qadam_soni)` funksiyasini yozing va uni 90, 91, 120, 144 va 59 gradus bilan çaqiring. Har birini `ranglar[i % 6]` bilan rangli qiling va qaysi burçak eng çiroyli naqş berganini yozing.
2. **Yulduzlar turkumi.** `yulduz(n, uzunlik)` funksiyasini umumiy formula `180 − 180 / n` bilan yozing (`n` toq son). 5, 7 va 9 qirrali yulduzlarni yonma-yon, turli ranglarda bōyab çizing.
3. **Koch qor parçasi.** Rekursiv `koch(uzunlik, daraja)` funksiyasini yozing: `daraja == 0` bōlsa — `forward(uzunlik)`; aks holda çiziqni 4 bōlakka bōlib, burilişlar `left(60)`, `right(120)`, `left(60)` bilan ōzini 4 marta `uzunlik / 3` bilan çaqirsin. Uçburçakning 3 tomoniga qōllab, qor parçasi hosil qiling.

:::quiz
? `for i in range(36): kvadrat(); t.left(10)` kodi nima çizadi?
- Bitta katta kvadrat
+ Markaz atrofida aylangan 36 ta kvadratdan iborat gul
- Spiral
- 36 qirrali yulduz
> Har bir kvadratdan keyin 10° buriliş: 36 × 10° = 360°, şuning uçun simmetrik gul hosil bōladi.
? Beş qirrali yulduz çiziş uçun toşbaqa neça gradusga burilişi kerak?
- 72°
- 108°
+ 144°
- 180°
> 5 × 144° = 720° — toşbaqa ikki marta aylanib, yulduz hosil qiladi.
? Rekursiv `daraxt()` funksiyasida `if uzunlik < 10: return` qatori nima uçun kerak?
+ Rekursiyani tōxtatiş uçun
- Daraxtni kattalaştiriş uçun
- Rangni ōzgartiriş uçun
- Heç qanday ahamiyati yōq
> Tōxtaş şarti bōlmasa, funksiya ōzini çeksiz çaqiradi va `RecursionError` yuz beradi.
:::
