Ōyin ōynayotganingizda ekranda oçkolar soni, qolgan jonlar, daraja raqami kōrinib turadi. Bu qiymatlar ōyin davomida ōzgaradi. Dastur ularni qayerda saqlaydi? Javob — **ōzgaruvçilarda**.

## Ōzgaruvçi nima?

**Ōzgaruvçi** — kompyuter xotirasidagi **nomlangan quti**. Qutiga qiymat solib qōyasiz, keyin uni nomi orqali olasiz yoki boşqa qiymat bilan almaştirasiz.

```python-run
yosh = 12
ism = "Dilnoza"
print(ism, yosh)
```

Bu yerda ikkita quti yaratildi: `yosh` nomli qutida `12` soni, `ism` nomli qutida `"Dilnoza"` matni saqlanmoqda.

Quyidagi animatsiyada har bir qator xotiradagi qutilarga qanday ta’sir qilişini qadam-baqadam kuzating.

::: widget variable-box

## Qiymat beriş (=)

`=` belgisi matematikadagi “teng” emas! Python’da u **“ōng tomondagi qiymatni çap tomondagi qutiga sol”** degan buyruq. Şuning uçun quyidagi yozuv matematikada ma’nosiz, dasturlaşda esa juda foydali:

```python-run
ochko = 10
ochko = ochko + 5
print(ochko)
```

Python bu qatorni şunday bajaradi:

1. Avval **ōng tomon** hisoblanadi: `ochko` qutisidagi 10 olinadi, unga 5 qōşiladi → 15.
2. Natija `ochko` qutisiga yoziladi. Eski qiymat (10) ōçib ketadi.

### Qisqa yozuvlar

| Tōliq yozuv | Qisqa yozuv | Ma’nosi |
|---|---|---|
| `x = x + 1` | `x += 1` | 1 ga oşiriş |
| `x = x - 3` | `x -= 3` | 3 ga kamaytiriş |
| `x = x * 2` | `x *= 2` | 2 baravar oşiriş |

## Turli tillarda

:::tabs
```python-run
ochko = 0
ochko = ochko + 10
print("Ochko:", ochko)
```
```scratch
event: ▶ bosilganda
variables: oçko ni `0` ga tenglaş
variables: oçko ni `10` ga ōzgartiriş
looks: (`Oçko: ` va oçko) ni birlaştir de
```
```cpp
#include <iostream>
int main() {
    int ochko = 0;
    ochko = ochko + 10;
    std::cout << "Oçko: " << ochko;
}
```
```javascript
let ochko = 0;
ochko = ochko + 10;
console.log("Ochko:", ochko);
```
:::

:::note C++ va Python farqi
C++ da ōzgaruvçi yaratişda uning turini (`int` — butun son) yoziş şart. Python esa turni qiymatga qarab ōzi aniqlaydi.
:::

## Ōzgaruvçiga nom beriş qoidalari

| Qoida | Tōḡri | Notōḡri |
|---|---|---|
| Harf yoki `_` bilan boşlanadi | `ball1`, `_son` | `1ball` |
| Faqat harf, raqam va `_` | `mening_yoshim` | `mening yoşim`, `yosh!` |
| Katta-kiçik harf farqlanadi | `Ism` va `ism` — boşqa-boşqa | — |
| Python sōzlari bōlmasligi kerak | `sinf` | `if`, `for`, `print` |

:::tip Yaxşi nom — yarim yeçim
Ōzgaruvçiga ma’noli nom bering: `a` ōrniga `narx`, `b` ōrniga `soni`. Bir oydan keyin kodingizni ōqiganingizda ōzingiz rahmat aytasiz!
:::

## Ikki ōzgaruvçi qiymatini almaştiriş

Ikkita stakandagi şarbatni almaştiriş uçun uçinçi bōş stakan kerak. Dasturda ham şunday:

```python-run
a = "olma"
b = "anor"
vaqtincha = a
a = b
b = vaqtincha
print(a, b)
```

Python’da buni bitta qatorda ham yoziş mumkin: `a, b = b, a`.

## Maşqlar

1. `ism`, `familiya` va `sinf` ōzgaruvçilarini yarating va ularni bitta `print()` bilan çiqaring.
2. `jon = 3` deb boşlang. Ōyinçi bitta jonni yōqotdi, keyin ikkita jon topdi. Natijani hisoblang.
3. Quyidagi kod nima çiqaradi? Avval ōylang, keyin tekşiring: `x = 5`, `y = x`, `x = 8`, `print(y)`.
4. `a, b = b, a` usuli bilan ikki son qiymatini almaştiring.

:::quiz
? `x = 4` keyin `x = x * 3` bajarilsa, x nimaga teng?
- 4
- 7
+ 12
- 43
> Avval ōng tomon: 4 * 3 = 12, sōng natija x ga yoziladi.
? Qaysi nom ōzgaruvçi uçun tōḡri?
- `2sinf`
- `mening ism`
+ `ball_soni`
- `for`
? Python’da `=` belgisi nimani bildiradi?
- Ikki qiymat tengligini tekşiriş
+ Qiymatni ōzgaruvçiga beriş
- Ikki sonni qōşiş
> Tenglikni tekşiriş uçun `==` işlatiladi (3-bob).
:::
