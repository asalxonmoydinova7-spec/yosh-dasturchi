Tabriklaymiz — siz dasturlaşning barça asosiy tuşunçalarini ōrgandingiz! Endi ularni birlaştirib, **haqiqiy ōyin** yaratamiz. Kompyuter 1 dan 100 gaça son ōylaydi, siz esa uni topişga harakat qilasiz. Har bir taxmindan keyin kompyuter “kattaroq” yoki “kiçikroq” deb maslahat beradi.

## Avval ōynab kōring

Dastur yozişdan oldin ōyin qanday işlaşini his qilib oliş foydali. Quyida ōyinning tayyor varianti — ōynab kōring, keyin “🤖 Kompyuter topsin” tugmasini bosing.

::: widget guess-number

## Masalani qismlarga ajratamiz

Katta dasturni birdaniga yoziş qiyin. Algoritmik fikrlaş bōyiça uni kiçik qadamlarga ajratamiz:

1. Tasodifiy son tanlaş. → `random` moduli
2. Foydalanuvçidan taxmin sōraş. → `input()`, `int()` (2-bob)
3. Taxminni son bilan taqqoslaş. → `if / elif / else` (3-bob)
4. Topilmagunça takrorlaş. → `while` (4-bob)
5. Urinişlarni sanaş. → ōzgaruvçi (2-bob)

## 1-qadam: tasodifiy son

Python’ning `random` modulida tasodifiy sonlar bilan işlovçi funksiyalar bor. Bir neça marta işga tuşirib kōring — har safar boşqa son çiqadi:

```python-run
import random
son = random.randint(1, 100)
print("Kompyuter ōylagan son:", son)
```

`import` buyruḡi tayyor modulni dasturga ulaydi, `randint(1, 100)` esa 1 dan 100 gaça (100 ham kiradi) tasodifiy butun son qaytaradi.

## 2–3-qadam: bitta taxmin

```python-run
import random
son = random.randint(1, 100)
taxmin = int(input("1 dan 100 gaça son kiriting: "))
if taxmin < son:
    print("Kattaroq son ayting!")
elif taxmin > son:
    print("Kiçikroq son ayting!")
else:
    print("Topdingiz!")
print("Son", son, "edi")
```

## 4–5-qadam: tōliq ōyin

Endi hammasini sikl içiga joylaymiz va urinişlarni sanaymiz:

:::tabs
```python-run
import random

son = random.randint(1, 100)
urinishlar = 0
print("Men 1 dan 100 gaça son ōyladim. Topa olasizmi?")

while True:
    taxmin = int(input("Taxminingiz: "))
    urinishlar += 1
    if taxmin < son:
        print(taxmin, "— kiçik. Kattaroq!")
    elif taxmin > son:
        print(taxmin, "— katta. Kiçikroq!")
    else:
        print("🎉 Topdingiz! Son", son, "edi.")
        print("Urinişlar soni:", urinishlar)
        break
```
```scratch
event: ▶ bosilganda
variables: son ni (`1` dan `100` gaça tasodifiy) ga tenglaş
variables: urinişlar ni `0` ga tenglaş
control: javob = son bōlgunça takrorlaş
  sensing: `Taxminingiz?` deb sōra va kut
  variables: urinişlar ni `1` ga ōzgartiriş
  control: agar javob < son bōlsa
    looks: `Kattaroq!` de `1` soniya
  control: agar javob > son bōlsa
    looks: `Kiçikroq!` de `1` soniya
looks: `Topdingiz!` de
```
```cpp
#include <iostream>
#include <cstdlib>
#include <ctime>
int main() {
    std::srand(std::time(nullptr));
    int son = std::rand() % 100 + 1, taxmin = 0, urinishlar = 0;
    while (taxmin != son) {
        std::cout << "Taxminingiz: ";
        std::cin >> taxmin;
        urinishlar++;
        if (taxmin < son) std::cout << "Kattaroq!\n";
        else if (taxmin > son) std::cout << "Kiçikroq!\n";
    }
    std::cout << "Topdingiz! Urinişlar: " << urinishlar;
}
```
```javascript
const son = Math.floor(Math.random() * 100) + 1;
let urinishlar = 0;
while (true) {
  const taxmin = Number(prompt("Taxminingiz:"));
  urinishlar++;
  if (taxmin < son) alert("Kattaroq!");
  else if (taxmin > son) alert("Kiçikroq!");
  else { alert(`Topdingiz! Urinişlar: ${urinishlar}`); break; }
}
```
:::

:::tip Eng tez strategiya
Har safar qolgan oraliqning **ōrtasini** ayting: 50, keyin 25 yoki 75 va hokazo. Har bir taxmin variantlarni ikki baravar kamaytiradi, şuning uçun 100 ta sondan istalganini **kōpi bilan 7 urinişda** topiş mumkin (2⁷ = 128 > 100). Bu usul **ikkiga bōlib qidiriş** (binary search) deyiladi va haqiqiy dasturlarda — masalan, luḡatdan sōz qidirişda — keng qōllaniladi.
:::

## Ōyinni yaxşilaş

Asosiy ōyin tayyor. Uni ōzingiz rivojlantiring:

| Yaxşilaş | Qaysi bilim kerak |
|---|---|
| Urinişlarni 7 ta bilan çeklaş | `if`, `break` |
| Murakkablik tanlaş: oson (1–10), ōrta (1–100), qiyin (1–1000) | `input()`, `if/elif` |
| Harf kiritilsa, xato bermasdan qayta sōraş | `str.isdigit()` |
| Ōyindan keyin “Yana ōynaysizmi?” | taşqi `while` sikli |
| Barça taxminlarni rōyxatda saqlaş va oxirida çiqariş | rōyxat, `append()` |
| Ōyinni funksiyaga joylaş: `oyin(eng_katta)` | `def`, parametr |

## Maşqlar

1. Urinişlar sonini 7 ta bilan çeklang. Urinişlar tugasa, “Yutqazdingiz” deb sonni kōrsating.
2. Ōyin oxirida natijaga qarab baho bering: 1–5 uriniş — “Daho!”, 6–8 — “Yaxşi”, 9 va undan kōp — “Maşq qiling”.
3. Teskari ōyin yozing: siz son ōylaysiz, kompyuter esa ikkiga bōlib qidiriş usulida topadi.
4. “Toş, qayçi, qoḡoz” ōyinini yozing (`random.choice(["toş", "qayçi", "qoḡoz"])`).

:::quiz
? `random.randint(1, 6)` qaysi qiymatni qaytara olmaydi?
- 1
- 6
+ 7
- 3
> randint ikkala çegarani ham ōz içiga oladi: 1 dan 6 gaça.
? Nega ōyin sikli `while True` bilan yozilgan?
- Sikl bir marta bajarilişi uçun
+ Urinişlar soni oldindan noma’lum, çiqiş break orqali
- for işlatib bōlmagani uçun
? Ikkiga bōlib qidirişda 1–100 oraliḡidagi birinçi taxmin qaysi?
- 1
+ 50
- 100
- Tasodifiy son
:::
