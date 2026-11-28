Har kuni biz kōplab qarorlar qabul qilamiz: “Havo sovuqmi? — Kurtka kiyaman”, “Uy vazifasi tugadimi? — Ōynaşim mumkin”. Har bir qarordan oldin biz biror narsani **tekşiramiz**. Dasturda bunday tekşiruv **taqqoslaş** orqali amalga oşiriladi.

## Taqqoslaş amallari

Taqqoslaş natijasi har doim `True` (rost) yoki `False` (yolḡon) bōladi.

| Amal | Ma’nosi | Misol | Natija |
|---|---|---|---|
| `==` | teng | `5 == 5` | `True` |
| `!=` | teng emas | `5 != 3` | `True` |
| `>` | katta | `2 > 7` | `False` |
| `<` | kiçik | `2 < 7` | `True` |
| `>=` | katta yoki teng | `5 >= 5` | `True` |
| `<=` | kiçik yoki teng | `4 <= 3` | `False` |

Taroziga sonlarni qōyib, turli amallarni sinab kōring:

::: widget compare

:::warning = va == ni adaştirmang!
`x = 5` — x ga 5 ni **beriş**. `x == 5` — x 5 ga tengmi, deb **sōraş**. Bitta `=` ni şartda işlatiş — eng kōp uçraydigan xatolardan biri.
:::

```python-run
yosh = 13
print(yosh > 12)
print(yosh == 14)
print(yosh != 14)
```

### Matnlarni taqqoslaş

Matnlar ham taqqoslanadi. Bunda katta-kiçik harf muhim:

```python-run
print("olma" == "olma")
print("Olma" == "olma")
print("parol123" != "parol")
```

## Mantiqiy amallar: and, or, not

Ba’zan bitta şart yetmaydi. Masalan, “Bugun şanba **va** havo yaxşi bōlsa — sayrga çiqamiz”. Bir neçta şartni birlaştiriş uçun mantiqiy amallar işlatiladi.

| Amal | Qaçon True | Misol | Natija |
|---|---|---|---|
| `and` (va) | ikkala şart ham True bōlsa | `5 > 3 and 2 > 1` | `True` |
| `or` (yoki) | kamida bittasi True bōlsa | `5 > 9 or 2 > 1` | `True` |
| `not` (emas) | şartni teskarisiga ōgiradi | `not 5 > 3` | `False` |

```python-run
yosh = 14
boy = 145
# Attraksionga kiriş: 12 yoşdan katta VA bōyi 140 sm dan baland
print(yosh >= 12 and boy >= 140)

kun = "yakşanba"
print(kun == "şanba" or kun == "yakşanba")   # dam oliş kunimi?
```

### Rostlik jadvali

| A | B | A and B | A or B |
|---|---|---|---|
| True | True | True | True |
| True | False | False | True |
| False | True | False | True |
| False | False | False | False |

## Turli tillarda

:::tabs
```python-run
ball = 85
print(ball >= 60 and ball <= 100)
```
```scratch
event: ▶ bosilganda
variables: ball ni `85` ga tenglaş
looks: < ball > 59 > va < ball < 101 > de
```
```cpp
#include <iostream>
int main() {
    int ball = 85;
    std::cout << (ball >= 60 && ball <= 100);  // 1 = true
}
```
```javascript
let ball = 85;
console.log(ball >= 60 && ball <= 100);
```
:::

:::note
C++ va JavaScript’da `and` ōrniga `&&`, `or` ōrniga `||`, `not` ōrniga `!` işlatiladi. JavaScript’da qat’iy tenglik `===` bilan tekşiriladi.
:::

## Maşqlar

1. `son = 15`. Son 10 dan katta **va** 20 dan kiçikligini tekşiring.
2. Foydalanuvçi kiritgan son musbatmi? `True`/`False` çiqaring.
3. Yil kabisa yilimi? Şart: yil 4 ga bōlinadi **va** 100 ga bōlinmaydi, **yoki** 400 ga bōlinadi. 2024, 1900 va 2000 yillarini tekşiring.
4. `not True or True` nimaga teng? Avval ōylang!

:::quiz
? `7 != 7` natijasi nima?
- True
+ False
- 7
- Xato
> 7 ōziga teng, demak “teng emas” degan gap yolḡon.
? `(3 > 1) and (2 > 5)` natijasi nima?
- True
+ False
> and — ikkala şart ham rost bōlişi kerak, ikkinçisi esa yolḡon.
? Qaysi biri “x 10 ga tengmi?” degan savolni tōḡri yozadi?
- `x = 10`
+ `x == 10`
- `x === 10`
- `x => 10`
:::
