Dōkonda olmalar kilogramm bilan, daftarlar dona bilan, içimliklar litr bilan ōlçanadi. Kompyuter ham ma’lumotlarni turlarga ajratadi, çunki har bir tur bilan har xil amallar bajariladi: sonlarni qōşiş mumkin, matnni esa harflarga ajratiş mumkin.

## Asosiy turlar

Python’da eng kōp işlatiladigan tōrtta tur:

| Tur | Nomi | Misollar | Qayerda işlatiladi |
|---|---|---|---|
| `int` | Butun son | `12`, `-5`, `0`, `2026` | yoş, soni, oçko |
| `float` | Haqiqiy (kasr) son | `3.14`, `-0.5`, `36.6` | narx, harorat, bōy |
| `str` | Matn (satr) | `"salom"`, `'A'`, `"123"` | ism, xabar, parol |
| `bool` | Mantiqiy qiymat | `True`, `False` | ōyin tugadimi? eşik oçiqmi? |

:::warning "42" va 42 — har xil narsa!
Qōştirnoq içidagi raqam **matn** hisoblanadi. `"42"` — str, `42` — int. Bu juda kōp xatolarning sababi.
:::

## type() funksiyasi

Qiymatning turini biliş uçun `type()` funksiyasidan foydalaniladi. Quyidagi animatsiyada istalgan qiymatni yozib, uning turini kōring.

::: widget type-checker

Endi ōzingiz Python’da tekşirib kōring:

```python-run
print(type(15))
print(type(15.0))
print(type("15"))
print(type(True))
```

## Turlar bilan amallar

Bir xil amal turli turlar uçun turliça işlaydi:

```python-run
print(5 + 3)        # sonlarni qōşiş → 8
print("5" + "3")    # matnlarni ulaş → 53
print("ha" * 3)     # matnni takrorlaş → hahaha
```

Lekin matn va sonni qōşib bōlmaydi — Python adaşib qoladi:

```python-run
yosh = 12
print("Men " + yosh + " yoşdaman")
```

Xato xabarini ōqing. Tuzatiş uçun sonni matnga aylantiriş kerak.

## Turni ōzgartiriş

| Funksiya | Nima qiladi | Misol | Natija |
|---|---|---|---|
| `int()` | Butun songa aylantiradi | `int("25")`, `int(7.9)` | `25`, `7` |
| `float()` | Kasr songa aylantiradi | `float("2.5")`, `float(3)` | `2.5`, `3.0` |
| `str()` | Matnga aylantiradi | `str(100)` | `"100"` |
| `bool()` | Mantiqiy qiymatga | `bool(0)`, `bool(5)` | `False`, `True` |

```python-run
yosh = 12
print("Men " + str(yosh) + " yoşdaman")
print(int("7") + int("3"))
print(int(9.99))   # kasr qismi taşlab yuboriladi
```

## Turli tillarda

:::tabs
```python-run
ism = "Sardor"     # str
yosh = 13          # int
boy = 1.58         # float
talaba = True      # bool
print(ism, yosh, boy, talaba)
```
```cpp
#include <iostream>
#include <string>
int main() {
    std::string ism = "Sardor";
    int yosh = 13;
    double boy = 1.58;
    bool talaba = true;
    std::cout << ism << " " << yosh << " " << boy << " " << talaba;
}
```
```javascript
let ism = "Sardor";   // string
let yosh = 13;        // number
let boy = 1.58;       // number
let talaba = true;    // boolean
console.log(ism, yosh, boy, talaba);
```
:::

:::note
JavaScript’da `int` va `float` ajratilmaydi — ikkalasi ham `number`. C++ da esa `true` ekranga `1` bōlib çiqadi.
:::

## Maşqlar

1. Tōrtta ōzgaruvçi yarating — har biri boşqa turda — va `type()` bilan tekşiring.
2. `"10" * 3` va `10 * 3` natijalarini taxmin qiling, keyin tekşiring.
3. `int("salom")` nima uçun xato beradi?
4. `narx = "15000"` matnidan foydalanib, 3 dona mahsulot narxini hisoblang.

:::quiz
? `type(3.0)` nima qaytaradi?
- int
+ float
- str
- bool
> Nuqtasi bor son — float, hatto kasr qismi 0 bōlsa ham.
? `"7" + "7"` natijasi nima?
- 14
+ "77"
- Xato
> Ikki matn ulanadi (konkatenatsiya).
? Qaysi biri bool turidagi qiymat?
- "True"
- true
+ True
- 1.0
> Python’da True katta harf bilan, qōştirnoqsiz yoziladi.
:::
