`for` sikli neça marta takrorlaş kerakligini oldindan bilganimizda qulay. Lekin ba’zan buni bilmaymiz: “tōḡri parol kiritilgunça sōra”, “ōyinçining joni tugagunça ōyna”. Bunday hollarda `while` sikli işlatiladi.

## while sikli

`while` sōzma-sōz “**hali … ekan**” degani. Sikl şart **rost bōlib turgan ekan**, takrorlanaveradi.

```python-run
n = 1
while n <= 5:
    print(n)
    n = n + 1
print("Tugadi!")
```

Bajariliş tartibi:

1. Şart tekşiriladi: `1 <= 5` → True → içidagi qatorlar bajariladi.
2. `n` 2 ga aylanadi, şart yana tekşiriladi…
3. `n` 6 bōlganda `6 <= 5` → False → sikl tōxtaydi va keyingi qatorga ōtiladi.

Raketa uçirişga teskari sanoqni animatsiyada kuzating — har bir aylanişda şart qanday tekşirilişiga e’tibor bering:

::: widget while-rocket

## Turli tillarda

:::tabs
```python-run
n = 5
while n > 0:
    print(n)
    n = n - 1
print("Start!")
```
```scratch
event: ▶ bosilganda
variables: n ni `5` ga tenglaş
control: n = 0 bōlgunça takrorlaş
  looks: n de `1` soniya
  variables: n ni `-1` ga ōzgartiriş
looks: `Start!` de
```
```cpp
#include <iostream>
int main() {
    int n = 5;
    while (n > 0) {
        std::cout << n << "\n";
        n--;
    }
    std::cout << "Start!";
}
```
```javascript
let n = 5;
while (n > 0) {
  console.log(n);
  n--;
}
console.log("Start!");
```
:::

:::note Scratch’da farq bor
Scratch’dagi “… bōlgunça takrorlaş” bloki şart **rost bōlganda tōxtaydi**. Python’dagi `while` esa şart **rost bōlganda davom etadi**. Şuning uçun şart teskari yoziladi: `n = 0 bōlgunça` ↔ `while n > 0`.
:::

## Çeksiz sikl xavfi

Agar sikl içida şartga ta’sir qiluvçi ōzgaruvçi ōzgarmasa, şart heç qaçon `False` bōlmaydi va dastur **abadiy** işlayveradi:

```python
n = 1
while n <= 5:
    print(n)
    # n = n + 1 qatori unutilgan — çeksiz sikl!
```

:::warning
Bu qōllanmadagi Python muhiti 5 soniyadan kōp işlagan dasturni avtomatik tōxtatadi. Kompyuteringizdagi Python’da esa dasturni **Ctrl + C** bilan tōxtatiş mumkin.
:::

## break va continue

| Buyruq | Vazifasi |
|---|---|
| `break` | Siklni darhol tōxtatadi |
| `continue` | Joriy aylanişni taşlab, keyingisiga ōtadi |

```python-run
# Parol sōraş: tōḡri kiritilgunça yoki 3 marta urinişgaça
urinish = 0
while True:
    parol = input("Parolni kiriting: ")
    urinish += 1
    if parol == "python":
        print("Kiriş ruxsat etildi ✅")
        break
    if urinish == 3:
        print("Urinişlar tugadi ❌")
        break
    print("Notōḡri, yana urinib kōring")
```

`while True` — ataylab yaratilgan çeksiz sikl, undan faqat `break` orqali çiqiladi. Bu usul ōyinlarda va menyularda juda kōp işlatiladi.

## for yoki while?

| Vaziyat | Tanlov |
|---|---|
| Takrorlaşlar soni ma’lum (10 marta, rōyxat elementlari) | `for` |
| Şart bajarilgunça (parol, ōyin tugagunça) | `while` |

## Maşqlar

1. `while` yordamida 10 dan 1 gaça teskari sanoqni çiqaring.
2. Foydalanuvçi 0 kiritmagunça sonlarni sōrang va ularning yiḡindisini hisoblang.
3. 1000 sonini neça marta 2 ga bōlsak (butun bōliş), 1 dan kiçik bōladi?
4. Sonning raqamlari yiḡindisini toping: `1234 → 10` (`% 10` va `// 10` dan foydalaning).

:::quiz
? `while` sikli qaçon tōxtaydi?
- Şart True bōlganda
+ Şart False bōlganda
- 10 marta takrorlangandan keyin
? Quyidagi kodda nima muammo bor: `x = 0`, `while x < 3:`, `print(x)`?
- Heç narsa
+ x ōzgarmaydi — çeksiz sikl
- Sintaksis xatosi
> Sikl içida x ni oşiriş kerak, masalan `x += 1`.
? `break` buyruḡi nima qiladi?
+ Sikldan darhol çiqadi
- Keyingi aylanişga ōtadi
- Dasturni qaytadan boşlaydi
:::
