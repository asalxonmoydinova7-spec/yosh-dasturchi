Tasavvur qiling, ōqituvçi sizga “1 dan 100 gaça bōlgan sonlarni ekranga çiqaradigan dastur yozing” dedi. 100 ta `print()` yozasizmi? Albatta yōq! Kompyuterning eng kuçli tomoni — bir işni çarçamasdan **ming marta takrorlaş**. Buning uçun **sikllar** işlatiladi.

## for sikli

`for` sikli biror amalni **oldindan ma’lum marta** takrorlaş uçun işlatiladi.

```python-run
for i in range(5):
    print("Salom!")
```

Bu kodni ōqiş oson: *“i ning range(5) dagi har bir qiymati uçun — Salom! deb çiqar”*. Natijada “Salom!” 5 marta çiqadi.

### Sikl ōzgaruvçisi

`i` — **sikl ōzgaruvçisi**. Har bir aylanişda u keyingi qiymatni oladi. Quyidagi animatsiyada `i` qanday ōzgarişini va har bir aylanişda nima bōlişini kuzating:

::: widget loop-animator

E’tibor bering: `range(4)` — bu **0, 1, 2, 3** sonlari. Hisob **0 dan** boşlanadi va **4 ning ōzi kirmaydi**.

## range() funksiyasi

| Yozuv | Qiymatlar | Izoh |
|---|---|---|
| `range(5)` | 0, 1, 2, 3, 4 | 0 dan 5 gaça (5 kirmaydi) |
| `range(1, 6)` | 1, 2, 3, 4, 5 | 1 dan 6 gaça |
| `range(0, 10, 2)` | 0, 2, 4, 6, 8 | 2 qadam bilan |
| `range(10, 0, -1)` | 10, 9, …, 1 | teskari tartibda |

```python-run
for son in range(1, 11):
    print(son, "x 7 =", son * 7)
```

Bu yerda 7 ga kōpaytiriş jadvali bor-yōḡi 2 qatorda yozildi!

## Turli tillarda

:::tabs
```python-run
for i in range(1, 6):
    print("Qadam", i)
```
```scratch
event: ▶ bosilganda
variables: i ni `1` ga tenglaş
control: `5` marta takrorlaş
  looks: (`Qadam ` va i ni birlaştiriş) de `1` soniya
  variables: i ni `1` ga ōzgartiriş
```
```cpp
#include <iostream>
int main() {
    for (int i = 1; i < 6; i++) {
        std::cout << "Qadam " << i << "\n";
    }
}
```
```javascript
for (let i = 1; i < 6; i++) {
  console.log("Qadam", i);
}
```
:::

## Yiḡindi hisoblaş

Sikllarning eng muhim qōllanilişlaridan biri — **jamlaş**. Buning uçun siklgaça “yiḡuvçi” ōzgaruvçi yaratiladi.

```python-run
jami = 0
for son in range(1, 101):
    jami = jami + son
print("1 dan 100 gaça yiḡindi:", jami)
```

:::note Gauss hikoyasi
Aytişlariça, kiçik Karl Gauss maktabda bu masalani bir neça soniyada yeçgan: 1+100, 2+99, 3+98… — har bir juftlik 101 ga teng, juftliklar soni 50 ta. 50 × 101 = 5050. Kompyuter esa 100 ta qōşişni bajaradi — lekin buni millisoniyada qiladi!
:::

## Matn bōylab sikl

`for` faqat sonlar bilan emas, matndagi har bir harf bilan ham işlay oladi:

```python-run
for harf in "PYTHON":
    print(harf)
```

## Sikl içida şart

Sikl va şartni birlaştirib, ança murakkab masalalarni yeçiş mumkin:

```python-run
for son in range(1, 21):
    if son % 3 == 0:
        print(son, "— 3 ga karrali")
```

## Maşqlar

1. 1 dan 20 gaça bōlgan juft sonlarni çiqaring (ikki usulda: `range` qadami bilan va `if` bilan).
2. Foydalanuvçi kiritgan son uçun kōpaytiriş jadvalini çiqaring.
3. 1 dan n gaça bōlgan sonlar kōpaytmasini (faktorial) hisoblang. `5! = 120`.
4. `"*" * i` yordamida yulduzçalardan zinapoya çizing (5 qavat).

:::quiz
? `range(3)` qanday sonlarni beradi?
+ 0, 1, 2
- 1, 2, 3
- 0, 1, 2, 3
- 3
> Hisob 0 dan boşlanadi va 3 ning ōzi kirmaydi.
? Quyidagi kod neçta qator çiqaradi: `for i in range(2, 8):` `print(i)`?
- 8
- 7
+ 6
- 5
> 2, 3, 4, 5, 6, 7 — jami 6 ta son.
? `range(10, 0, -2)` dagi birinçi va oxirgi sonlar?
+ 10 va 2
- 10 va 0
- 8 va 2
:::
