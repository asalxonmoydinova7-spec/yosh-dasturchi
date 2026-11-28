Dasturlaş faqat sonlar va matnlar emas — kod yordamida çiroyli rasmlar ham çiziş mumkin! Python’ning **turtle** (toşbaqa) moduli bunga eng oson yōl. Ekranda qalam uşlagan toşbaqa bor: siz buyruq berasiz, u yuradi va izidan çiziq qoladi.

## Asosiy buyruqlar

| Buyruq | Vazifasi |
|---|---|
| `forward(100)` | 100 qadam oldinga yuriş |
| `backward(50)` | 50 qadam orqaga yuriş |
| `left(90)` | 90° çapga buriliş |
| `right(45)` | 45° ōngga buriliş |
| `penup()` / `pendown()` | Qalamni kōtariş / tuşiriş |
| `color("red")` | Qalam rangini ōzgartiriş |
| `circle(50)` | Radiusi 50 bōlgan aylana çiziş |

## Birinçi rasm: kvadrat

:::tabs
```python
import turtle
t = turtle.Turtle()

t.forward(100)
t.left(90)
t.forward(100)
t.left(90)
t.forward(100)
t.left(90)
t.forward(100)
t.left(90)

turtle.done()
```
```scratch
event: ▶ bosilganda
pen: hammasini tozalaş
pen: qalamni tuşiriş
motion: `100` qadam yuriş
motion: ↺ `90` gradusga buriliş
motion: `100` qadam yuriş
motion: ↺ `90` gradusga buriliş
motion: `100` qadam yuriş
motion: ↺ `90` gradusga buriliş
motion: `100` qadam yuriş
```
:::

Kodda bir xil ikki qator 4 marta takrorlanyapti. Nimani eslatadi? Tōḡri — **sikl**!

```python
import turtle
t = turtle.Turtle()

for i in range(4):
    t.forward(100)
    t.left(90)

turtle.done()
```

:::note turtle brauzerda işlamaydi
`turtle` moduli alohida oyna oçadi, şuning uçun bu sahifada işga tuşirib bōlmaydi. Uni kompyuteringizdagi Python’da (IDLE yoki VS Code) sinab kōring yoki pastdagi animatsiya va **“Toşbaqa rassom”** ōyinidan foydalaning — u yerda aynan şu buyruqlar işlaydi!
:::

## Muntazam kōpburçaklar

Toşbaqa kōpburçak çizib, boşlanḡiç joyiga qaytişi uçun jami **360°** ga burilişi kerak. Demak, `n` burçakli şaklda har bir buriliş `360 / n` gradus bōladi.

| Şakl | Tomonlar | Buriliş |
|---|---|---|
| Uçburçak | 3 | 120° |
| Kvadrat | 4 | 90° |
| Beşburçak | 5 | 72° |
| Oltiburçak | 6 | 60° |
| Sakkizburçak | 8 | 45° |

Tomonlar sonini ōzgartirib, toşbaqa qanday çizişini kuzating:

::: widget polygon-turtle

Tomonlar soni kōpaygan sari şakl **aylanaga** yaqinlaşib boradi. Aslida `circle()` buyruḡi ham juda kōp tomonli kōpburçak çizadi!

## Funksiya bilan universal çizḡiç

6-bobda ōrgangan funksiyalarni qōllab, istalgan kōpburçakni çizadigan buyruq yaratamiz:

```python
import turtle
t = turtle.Turtle()

def kopburchak(n, uzunlik):
    for i in range(n):
        t.forward(uzunlik)
        t.left(360 / n)

kopburchak(3, 100)
kopburchak(6, 60)
kopburchak(10, 40)
turtle.done()
```

## Yulduz va naqşlar

Yulduz çiziş uçun toşbaqa 144° ga burilişi kerak — u şaklni ikki marta aylanib çiqadi (5 × 144 = 720 = 2 × 360):

```python
for i in range(5):
    t.forward(150)
    t.right(144)
```

Sikl içida sikl yordamida ajoyib naqşlar hosil bōladi — masalan, 36 ta kvadratni har safar 10° burib çizsak, gul paydo bōladi:

```python
for i in range(36):
    for j in range(4):
        t.forward(100)
        t.left(90)
    t.left(10)
```

:::tip Geometriya bilan boḡliqlik
Toşbaqa grafikasi matematika darsidagi burçaklar, kōpburçaklar va simmetriyani “jonli” tuşunişga yordam beradi. Masalan, nega uçburçak burçaklari yiḡindisi 180°, taşqi buriliş esa 120° ekanini ōzingiz tekşirib kōrişingiz mumkin.
:::

## Maşqlar

1. Teng tomonli uçburçak çizing (tomoni 120).
2. `kopburchak` funksiyasidan foydalanib, bir markazdan 3 dan 8 gaça tomonli şakllarni çizing.
3. `color()` va `penup()`/`pendown()` yordamida svetofor çizing (3 ta rangli aylana).
4. Har safar uzunligi 5 qadamga oşadigan spiral çizing (`forward(i * 5)`).

:::quiz
? Oltiburçak çizişda toşbaqa har safar neça gradusga buriladi?
- 90°
+ 60°
- 45°
- 120°
> 360 / 6 = 60.
? `penup()` buyruḡidan keyin `forward(50)` nima qiladi?
- Çiziq çizadi
+ Çiziq çizmasdan 50 qadam yuradi
- Heç narsa qilmaydi
? Kvadratni eng qisqa qaysi kod çizadi?
+ 4 marta takrorlanuvçi for içida forward va left
- 8 ta alohida buyruq
- circle(4)
:::
