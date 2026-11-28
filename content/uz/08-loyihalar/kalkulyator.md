Telefoningizdagi kalkulyator oddiy kōrinadi, lekin u juda “aqlli”: notōḡri tugma bosilsa buzilmaydi, nolga bōlişda “Xato” deydi va natijani keyingi amalda işlatişga imkon beradi. Bu loyiha-darsda şunday **aqlli kalkulyator** yaratamiz. U uçun oldingi boblardagi deyarli barça bilimlar kerak bōladi: ōzgaruvçilar va `input()` (2-bob), şartlar va `match` (3-bob), `while` sikli (4-bob), luḡat (10-bob) va funksiyalar (6-bob).

## Amallarni tanlaş mantiqi

### Masalani qismlarga ajratamiz

Katta dasturni birdaniga yoziş qiyin. Uni kiçik, mustaqil qismlarga bōlamiz:

1. **Kiritiş:** foydalanuvçidan birinçi son, amal belgisi va ikkinçi sonni oliş.
2. **Tekşiriş:** son haqiqatan ham sonmi? Amal belgisi bizga ma’lummi?
3. **Hisoblaş:** belgiga qarab kerakli amalni bajariş.
4. **Çiqariş:** natijani çiroyli kōrinişda kōrsatiş.
5. **Takrorlaş:** foydalanuvçi “çiqiş” demagunça qaytadan sōraş.

### Amalni tanlaşning uç usuli

| Usul | Kod | Qaçon qulay |
|---|---|---|
| `if / elif` zanjiri | `if amal == "+": ...` `elif amal == "-": ...` | Amallar kam bōlsa |
| `match / case` | `case "+": ...` | Kōp variant, ōqiş oson (3.3-dars) |
| Luḡat + funksiyalar | `AMALLAR[amal](a, b)` | Yangi amal qōşiş eng oson |

Uçinçi usul eng “aqlli”: amallar luḡatda saqlanadi, **kalit — belgi, qiymat — funksiya**. Yangi amal qōşiş uçun luḡatga bitta qator yoziş kifoya.

```python-run
def qosh(a, b): return a + b
def ayir(a, b): return a - b

AMALLAR = {"+": qosh, "-": ayir, "*": lambda a, b: a * b}
print(AMALLAR["+"](7, 3))   # 10
print(AMALLAR["*"](7, 3))   # 21
print("%" in AMALLAR)       # False — bunday amal yōq
```

`lambda a, b: a * b` — nomsiz qisqa funksiya; `def kopaytir(a, b): return a * b` bilan bir xil.

## Nolga bōliş xatosini oldini oliş

### Xatolar dasturni “sindiradi”

Ikki xil xato kalkulyatorni tōxtatib qōyişi mumkin:

| Holat | Xato | Sabab |
|---|---|---|
| `10 / 0` | `ZeroDivisionError` | Matematikada nolga bōlib bōlmaydi |
| `float("beş")` | `ValueError` | Matnni songa aylantirib bōlmaydi |

### Ikki himoya usuli

**1. Oldindan tekşiriş (`if`):** amalni bajarişdan oldin xavfli holatni tekşiramiz.

```python
if amal == "/" and b == 0:
    print("Nolga bōlib bōlmaydi!")
```

**2. Xatoni uşlaş (`try / except`):** xavfli kodni `try` içiga joylaymiz; xato yuz bersa, dastur tōxtamaydi — `except` bloki bajariladi.

```python-run
for matn in ["12", "3.5", "beş", "0"]:
    try:
        son = float(matn)
        print(f"{matn!r} → son: {son}, 100 / son = {100 / son}")
    except ValueError:
        print(f"{matn!r} → bu son emas!")
    except ZeroDivisionError:
        print(f"{matn!r} → nolga bōlib bōlmaydi!")
```

:::tip Qaysi biri yaxşiroq?
Oldindan aniq biliş mumkin bōlgan holatlar uçun (`b == 0`) — `if`. Oldindan tekşiriş qiyin bōlgan holatlar uçun (foydalanuvçi nima yozişini bilmaymiz) — `try / except`. Haqiqiy dasturlarda ikkalasi birga işlatiladi.
:::

:::warning Hamma xatoni jim yutmang
`except:` (turi kōrsatilmagan) barça xatolarni uşlaydi — hatto dasturdagi ōz xatoingizni ham yaşiradi. Har doim aniq xato turini yozing: `except ValueError:`.
:::

## Hayotiy misol: dōkonçining kalkulyatori

Dōkon sotuvçisi kun bōyi hisob-kitob qiladi: narxlarni qōşadi, çegirmani ayiradi, umumiy summani xaridorlar soniga bōladi. Unga **tōxtamasdan** işlaydigan, xatoli kiritişda “sinmaydigan” va oxirgi natijani **eslab qoladigan** kalkulyator kerak (`ans` sōzi oldingi natijani bildiradi).

## Blok-sxema

```mermaid
flowchart TD
    A(["Boşlaş"]) --> B[/"a, amal, b ni kiritiş"/]
    B --> C{"amal == chiqish?"}
    C -- "Ha" --> Z(["Tugaş"])
    C -- "Yōq" --> D{"a va b son bōldimi?"}
    D -- "Yōq" --> E[/"Xato: son kiriting"/]
    D -- "Ha" --> F{"amal luḡatda bormi?"}
    F -- "Yōq" --> G[/"Noma’lum amal"/]
    F -- "Ha" --> H{"amal == / va b == 0 ?"}
    H -- "Ha" --> I[/"Nolga bōlib bōlmaydi"/]
    H -- "Yōq" --> J["natija = AMALLAR[amal](a, b)"]
    J --> K[/"natija ni çiqariş, ans = natija"/]
    E --> B
    G --> B
    I --> B
    K --> B
```

## Uç tilda kod

:::tabs
```python-run
AMALLAR = {
    "+": lambda a, b: a + b,
    "-": lambda a, b: a - b,
    "*": lambda a, b: a * b,
    "/": lambda a, b: a / b,
    "**": lambda a, b: a ** b,
    "%": lambda a, b: a % b,
}

def son_ol(matn, ans):
    if matn.strip().lower() == "ans":   # oldingi natija
        return ans
    return float(matn)                  # ValueError bōlişi mumkin

def hisobla(a, amal, b):
    if amal not in AMALLAR:
        return None, f"Noma’lum amal: {amal}"
    if amal in ("/", "%") and b == 0:
        return None, "Nolga bōlib bōlmaydi!"
    return AMALLAR[amal](a, b), None

ans = 0
print("Aqlli kalkulyator. Amallar:", " ".join(AMALLAR), "| çiqiş: q")
while True:
    amal = input("Amal (+ - * / ** % yoki q): ").strip()
    if amal == "q":
        print("Xayr!")
        break
    try:
        a = son_ol(input("Birinçi son (yoki ans): "), ans)
        b = son_ol(input("Ikkinçi son (yoki ans): "), ans)
    except ValueError:
        print("⚠️ Iltimos, son kiriting.")
        continue
    natija, xato = hisobla(a, amal, b)
    if xato:
        print("⚠️", xato)
    else:
        ans = natija
        print(f"✅ {a:g} {amal} {b:g} = {natija:g}")
```
```scratch
event: ▶ bosilganda
control: doimo takrorlaş
  sensing: `Birinçi son?` deb sōraş va kutiş
  variables: a ni (javob) ga tenglaş
  sensing: `Amal (+ - * /)?` deb sōraş va kutiş
  variables: amal ni (javob) ga tenglaş
  sensing: `Ikkinçi son?` deb sōraş va kutiş
  variables: b ni (javob) ga tenglaş
  control: agar ((amal = `/`) va (b = `0`)) bōlsa
    looks: `Nolga bōlib bōlmaydi!` ni `2` soniya de
  control: aks holda
    control: agar (amal = `+`) bōlsa
      looks: ((a) + (b)) ni `2` soniya de
    control: agar (amal = `*`) bōlsa
      looks: ((a) * (b)) ni `2` soniya de
```
```cpp
#include <iostream>
using namespace std;

int main() {
    double a, b;
    char amal;
    cout << "Misol kiriting (masalan 8 / 2), çiqiş: 0 q 0" << endl;
    while (cin >> a >> amal >> b) {
        if (amal == 'q') break;
        switch (amal) {                  // C++ dagi match ning ōxşaşi
            case '+': cout << a + b << endl; break;
            case '-': cout << a - b << endl; break;
            case '*': cout << a * b << endl; break;
            case '/':
                if (b == 0) cout << "Nolga bōlib bōlmaydi!" << endl;
                else cout << a / b << endl;
                break;
            default: cout << "Noma'lum amal: " << amal << endl;
        }
    }
    if (cin.fail()) cout << "Son kiritilmadi - dastur tugadi." << endl;
}
```
:::

:::note Tillar orasidagi farq
C++ da `match` ōrniga `switch` işlatiladi; har bir `case` oxirida `break` yoziş şart, aks holda keyingi `case` ham bajariladi. C++ da butun sonni nolga bōliş dasturni butunlay tōxtatadi, şuning uçun tekşiruv ayniqsa muhim. Scratch’da nolga bōliş xato bermaydi — `Infinity` (çeksizlik) natijasini çiqaradi.
:::

## Kodni batafsil tuşuntiriş

- `AMALLAR` luḡati — kalkulyatorning “yuragi”. Kalit — belgi, qiymat — `lambda` funksiya. `"**"` (daraja) va `"%"` (qoldiq) qōşiş uçun ikki qator kifoya bōldi.
- `son_ol()` — kiritilgan matnni songa aylantiradi va `ans` sōzini oldingi natija bilan almaştiradi. U `float()` dagi `ValueError` ni ōzi uşlamaydi — xato çaqirgan joyda (`try` içida) uşlanadi.
- `hisobla()` **ikki qiymat** qaytaradi: `(natija, xato)` (6.3-dars). Xato bōlsa natija `None`, aks holda xato `None` — çaqiruvçi kod qaysi biri borligiga qarab iş tutadi.
- `if amal in ("/", "%") and b == 0` — nolga bōlişni **oldindan** tekşiriş: hisoblaşga yetib bormaymiz ham.
- `while True:` + `break` — çeksiz sikl, foydalanuvçi `q` yozganda tōxtaydi. `continue` — xatoli kiritişdan keyin siklni boşidan boşlaydi.
- `{a:g}` — sonni “ortiqça nolsiz” çiqaradi: `8.0` emas, `8`; `2.5` esa `2.5` bōlib qoladi.
- Brauzerda `input()` har safar alohida maydon oçadi — kalkulyator bilan bemalol “suhbatlaşing”.

## Amaliy maşqlar

1. **Yangi amallar.** Kalkulyatorga `"//"` (butun bōliş), `"max"` va `"min"` amallarini qōşing. `"sqrt"` amali uçun ikkinçi son sōralmasin (`math.sqrt`, 6.4-dars) va manfiy son uçun xato çiqarilsin.
2. **Tarix.** Har bir muvaffaqiyatli hisobni `tarix` rōyxatiga `"8 / 2 = 4"` kōrinişida saqlang. `h` amali barça tarixni raqamlab çiqarsin (`enumerate`), `c` esa tarixni tozalasin.
3. **Bir qatorli kiritiş.** Foydalanuvçi butun misolni bitta qatorda yozsin: `12.5 * 4`. `split()` bilan uni uç qismga ajrating. Qismlar soni 3 bōlmasa yoki sonlar notōḡri bōlsa, tuşunarli xabar çiqaring.

:::quiz
? `10 / 0` bajarilganda Python qanday xato beradi?
- `ValueError`
+ `ZeroDivisionError`
- `TypeError`
- Xato bermaydi, 0 çiqadi
> Nolga bōliş matematik jihatdan aniqlanmagan, Python `ZeroDivisionError` beradi.
? `try: son = float("salom") except ValueError: print("Xato")` nima çiqaradi?
+ `Xato`
- `salom`
- `0.0`
- Dastur tōxtaydi
> `float("salom")` `ValueError` beradi, u `except ValueError` bloki tomonidan uşlanadi.
? `AMALLAR = {"+": lambda a, b: a + b}` bōlsa, `AMALLAR["+"](2, 3)` nimaga teng?
- `"2+3"`
- `23`
+ `5`
- `KeyError`
> Luḡatdan `"+"` kaliti bōyiça funksiya olinadi va `(2, 3)` argumentlari bilan çaqiriladi.
:::
