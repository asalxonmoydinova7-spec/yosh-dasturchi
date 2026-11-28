Endi algoritmni haqiqiy dasturga aylantiriş vaqti keldi. Python’dagi birinçi va eng kōp işlatiladigan buyruq — `print()`. U qavs içidagi narsani **ekranga çiqaradi**.

## print() funksiyasi

```python-run
print("Salom, dunyo!")
print("Men Python ōrganyapman")
print(2026)
```

E’tibor bering:

- Matn **qōştirnoq** içida yoziladi: `"Salom"` yoki `'Salom'`.
- Sonlar qōştirnoqsiz yoziladi: `2026`.
- Har bir `print()` natijani **yangi qatordan** boşlaydi.
- Dastur yuqoridan pastga, qatorma-qator bajariladi.

### Bir neçta qiymat çiqariş

`print()` içiga vergul bilan bir neçta qiymat yoziş mumkin — ular orasiga avtomatik bōş joy qōyiladi.

```python-run
print("Mening yoşim", 12, "da")
print("2 + 3 =", 2 + 3)
```

Ikkinçi qatorga qarang: qōştirnoq içidagi `2 + 3 =` — oddiy matn, qōştirnoqsiz `2 + 3` esa **hisoblanadi** va 5 çiqadi.

## Turli tillarda

:::tabs
```python-run
print("Salom!")
print("Ismim — Aziz")
```
```scratch
event: ▶ bosilganda
looks: `Salom!` de `2` soniya
looks: `Ismim — Aziz` de `2` soniya
```
```cpp
#include <iostream>
using namespace std;
int main() {
    cout << "Salom!" << endl;
    cout << "Ismim — Aziz" << endl;
    return 0;
}
```
```javascript
console.log("Salom!");
console.log("Ismim — Aziz");
```
:::

Python’da dastur atigi ikki qator, C++ da esa qōşimça “xizmat” qatorlari kerak. Şuning uçun dasturlaşni Python’dan boşlaş qulay.

## Izohlar

`#` belgisidan keyin yozilgan matn **izoh** deyiladi. Python uni e’tiborsiz qoldiradi — izohlar odamlar uçun yoziladi.

```python-run
# Bu dastur ōquvçi haqida ma’lumot çiqaradi
print("Ism: Malika")   # ism
print("Sinf: 6-B")     # sinf
# print("Bu qator bajarilmaydi")
```

## Maxsus belgilar

| Yozuv | Ma’nosi | Misol | Natija |
|---|---|---|---|
| `\n` | Yangi qator | `print("A\nB")` | A va B alohida qatorda |
| `sep=` | Qiymatlar orasidagi belgi | `print(1, 2, 3, sep="-")` | `1-2-3` |
| `end=` | Oxiridagi belgi | `print("A", end="!")` | `A!` |

```python-run
print("1-qator\n2-qator")
print(25, 11, 2026, sep=".")
print("Yuklanmoqda", end="...")
print(" tayyor!")
```

## Keng tarqalgan xatolar

Yangi boşlovçilar kōpinça quyidagi xatolarni qiladi. Har birini işga tuşirib, xato xabarini ōqing va tuzating.

| Notōḡri | Muammo | Tōḡri |
|---|---|---|
| `print("Salom)` | Qōştirnoq yopilmagan | `print("Salom")` |
| `Print("Salom")` | Katta harf — Python farqlaydi | `print("Salom")` |
| `print Salom` | Qavs va qōştirnoq yōq | `print("Salom")` |
| `print("Salom"` | Qavs yopilmagan | `print("Salom")` |

```python-run
Print("Bu yerda xato bor")
```

:::warning Katta va kiçik harflar
Python uçun `print`, `Print` va `PRINT` — uç xil sōz. Buyruqlar har doim kiçik harf bilan yoziladi.
:::

## Maşqlar

1. Ekranga ōzingiz haqingizda 3 qator ma’lumot çiqaring: ism, yoş, sevimli fan.
2. Bitta `print()` va `\n` yordamida uçburçak çizing: birinçi qatorda `*`, ikkinçisida `**`, uçinçisida `***`.
3. `sep=` yordamida bugungi sanani `25/11/2026` kōrinişida çiqaring.
4. Kalkulyator sifatida foydalaning: `print(125 * 8)` natijasi qança?

:::quiz
? `print("3 + 4")` nima çiqaradi?
- 7
+ 3 + 4
- Xato
> Qōştirnoq içidagi hamma narsa oddiy matn sifatida çiqadi.
? `print(3 + 4)` nima çiqaradi?
+ 7
- 3 + 4
- 34
? Python qaysi qatorni bajarmaydi?
- `print("# salom")`
+ `# print("salom")`
- `print("salom") # izoh`
> `#` bilan boşlangan qator tōliq izoh. Birinçi variantda esa `#` qōştirnoq içida — u matnning bir qismi.
:::
