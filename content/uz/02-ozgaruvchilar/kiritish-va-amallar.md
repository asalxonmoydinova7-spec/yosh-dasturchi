Hozirça dasturlarimiz har safar bir xil natija çiqarardi. Haqiqiy dastur esa **foydalanuvçi bilan muloqot qiladi**: savol beradi, javobni oladi va unga qarab işlaydi. Buning uçun `input()` funksiyasi işlatiladi.

## input() — foydalanuvçidan ma’lumot oliş

```python-run
ism = input("Ismingiz nima? ")
print("Salom,", ism + "!")
```

“▶ Işga tuşiriş”ni bosing — brauzer oynasi oçilib, ismingizni sōraydi.

:::warning input() har doim matn qaytaradi
Foydalanuvçi `15` deb yozsa ham, `input()` uni `"15"` matni sifatida qaytaradi. Hisoblaş uçun uni `int()` yoki `float()` bilan songa aylantiriş kerak.
:::

```python-run
yosh = int(input("Yoşingiz neçada? "))
print("Keyingi yil", yosh + 1, "yoşga tōlasiz")
```

## Arifmetik amallar

Python ajoyib kalkulyator. Quyidagi laboratoriyada a va b ni ōzgartiring va barça amallar natijasini kuzating.

::: widget operator-explorer

| Amal | Belgi | Misol | Natija |
|---|---|---|---|
| Qōşiş | `+` | `7 + 3` | `10` |
| Ayiriş | `-` | `7 - 3` | `4` |
| Kōpaytiriş | `*` | `7 * 3` | `21` |
| Bōliş | `/` | `7 / 2` | `3.5` |
| Butun bōliş | `//` | `7 // 2` | `3` |
| Qoldiq | `%` | `7 % 2` | `1` |
| Daraja | `**` | `2 ** 3` | `8` |

### Amallar tartibi

Python matematikadagi tartibga amal qiladi: avval qavslar, keyin daraja, keyin kōpaytiriş va bōliş, oxirida qōşiş va ayiriş.

```python-run
print(2 + 3 * 4)      # 14, çunki avval 3 * 4
print((2 + 3) * 4)    # 20, çunki avval qavs
print(2 ** 3 ** 2)    # 512 — daraja ōngdan çapga
```

## // va % — juda foydali juftlik

Ular birgalikda “neçta tōliq siḡadi va qança qoladi” degan savolga javob beradi.

```python-run
konfet = 23
bolalar = 5
print("Har biriga:", konfet // bolalar)
print("Ortib qoladi:", konfet % bolalar)
```

:::tip Soat va daqiqa
200 daqiqa neça soat? `200 // 60 = 3` soat va `200 % 60 = 20` daqiqa. Bu usul vaqt, pul va ōlçov birliklarini hisoblaşda kōp işlatiladi.
:::

## Kiçik loyiha: tōrtburçak kalkulyatori

:::tabs
```python-run
a = float(input("Uzunligi: "))
b = float(input("Eni: "))
print("Yuzi:", a * b)
print("Perimetri:", 2 * (a + b))
```
```scratch
event: ▶ bosilganda
sensing: `Uzunligi?` deb sōra va kut
variables: a ni javob ga tenglaş
sensing: `Eni?` deb sōra va kut
variables: b ni javob ga tenglaş
looks: a * b de
```
```cpp
#include <iostream>
int main() {
    double a, b;
    std::cout << "Uzunligi: "; std::cin >> a;
    std::cout << "Eni: ";      std::cin >> b;
    std::cout << "Yuzi: " << a * b << "\n";
    std::cout << "Perimetri: " << 2 * (a + b);
}
```
```javascript
const a = Number(prompt("Uzunligi:"));
const b = Number(prompt("Eni:"));
console.log("Yuzi:", a * b);
console.log("Perimetri:", 2 * (a + b));
```
:::

## Maşqlar

1. Ikki sonni sōrab, ularning yiḡindisi, ayirmasi va kōpaytmasini çiqaring.
2. Foydalanuvçi tuḡilgan yilini kiritsin — dastur uning yoşini hisoblasin.
3. Soniyalar sonini kiriting va uni “X daqiqa Y soniya” kōrinişida çiqaring (`//` va `%`).
4. Doira radiusini sōrab, yuzini hisoblang (`3.14 * r ** 2`).

:::quiz
? `17 // 5` nimaga teng?
- 3.4
+ 3
- 2
- 4
> Butun bōliş: 5 soni 17 içida 3 marta tōliq siḡadi.
? `17 % 5` nimaga teng?
- 3
+ 2
- 0
- 3.4
> 17 = 5 * 3 + 2, qoldiq 2.
? `input()` qanday turdagi qiymat qaytaradi?
- int
- float
+ str
- Kiritilgan narsaga qarab
> Har doim matn — songa aylantiriş uçun int() yoki float() kerak.
:::
