Endi taqqoslaşni bilamiz. Keyingi qadam — uning natijasiga qarab dasturga **turli işlarni bajariş**ni ōrgatiş. Buning uçun `if` (agar), `elif` (aks holda agar) va `else` (aks holda) operatorlari işlatiladi.

## if operatori

```python-run
harorat = 30
if harorat > 25:
    print("Bugun issiq!")
    print("Kōp suv içing.")
print("Ob-havo ma’lumoti tugadi.")
```

Tuzilişiga e’tibor bering:

1. `if` sōzidan keyin **şart** yoziladi.
2. Qator oxirida **ikki nuqta** `:` qōyiladi.
3. Şart bajarilganda işlaydigan qatorlar **4 bōş joy** bilan içkariga suriladi (çekiniş).
4. Surilmagan qator — şartga boḡliq emas, u har doim bajariladi.

:::warning Çekiniş — Python’ning qoidasi
Boşqa tillarda bloklar `{ }` qavslar bilan ajratiladi, Python’da esa **çekiniş** bilan. Çekinişni notōḡri qōysangiz, `IndentationError` xatosi çiqadi.
:::

## if … else

Şart bajarilmaganda boşqa iş qiliş uçun `else` qōşiladi:

```python-run
son = int(input("Son kiriting: "))
if son >= 0:
    print("Musbat son yoki nol")
else:
    print("Manfiy son")
```

## if … elif … else

Variantlar ikkitadan kōp bōlsa, `elif` işlatiladi. Python şartlarni **yuqoridan pastga** tekşiradi va **birinçi** rost şartni bajaradi — qolganlari tekşirilmaydi ham.

Quyidagi animatsiyada ballni ōzgartirib, qaysi şartlar tekşirilişini kuzating:

::: widget grade-checker

:::tabs
```python-run
ball = 78
if ball >= 86:
    print("5 - A’lo")
elif ball >= 71:
    print("4 - Yaxşi")
elif ball >= 56:
    print("3 - Qoniqarli")
else:
    print("2 - Qoniqarsiz")
```
```scratch
event: ▶ bosilganda
variables: ball ni `78` ga tenglaş
control: agar ball > 85 bōlsa
  looks: `5 - A’lo` de
control: aks holda
  control: agar ball > 70 bōlsa
    looks: `4 - Yaxşi` de
  control: aks holda
    looks: `3 yoki 2` de
```
```cpp
#include <iostream>
int main() {
    int ball = 78;
    if (ball >= 86)      std::cout << "5 - A'lo";
    else if (ball >= 71) std::cout << "4 - Yaxşi";
    else if (ball >= 56) std::cout << "3 - Qoniqarli";
    else                 std::cout << "2 - Qoniqarsiz";
}
```
```javascript
let ball = 78;
if (ball >= 86)      console.log("5 - A'lo");
else if (ball >= 71) console.log("4 - Yaxşi");
else if (ball >= 56) console.log("3 - Qoniqarli");
else                 console.log("2 - Qoniqarsiz");
```
:::

:::tip Nega tartib muhim?
Agar `ball >= 56` şartini birinçi qōysak, 95 ball olgan ōquvçi ham “Qoniqarli” bōlib qoladi — çunki 95 ≥ 56 rost va Python boşqa şartlarni tekşirmaydi. Şuning uçun şartlarni **eng qat’iyidan** boşlang.
:::

## Içma-iç şartlar

`if` içida yana `if` yoziş mumkin. Har bir içki daraja yana 4 bōş joy bilan suriladi.

```python-run
login = "ali"
parol = "12345"
if login == "ali":
    if parol == "12345":
        print("Xuş kelibsiz, Ali!")
    else:
        print("Parol notōḡri")
else:
    print("Bunday foydalanuvçi yōq")
```

Kōpinça içma-iç şartni `and` bilan soddalaştiriş mumkin: `if login == "ali" and parol == "12345":`.

## Maşqlar

1. Son kiritilsin. Dastur u juft yoki toq ekanini aytsin.
2. Harorat kiritilsin: 0 dan past — “Muz”, 0–20 — “Salqin”, 21–30 — “Iliq”, 30 dan yuqori — “Issiq”.
3. Uçta son kiritilsin. Eng kattasini toping (`max()` işlatmasdan).
4. Oddiy kalkulyator: ikki son va amal belgisi (`+`, `-`, `*`, `/`) kiritilsin, natija çiqarilsin. Nolga bōlişni tekşirişni unutmang!

:::quiz
? `ball = 90` bōlsa, yuqoridagi baholaş dasturi nima çiqaradi?
+ 5 - A’lo
- 4 - Yaxşi
- 5 - A’lo va 4 - Yaxşi
> Birinçi rost şart bajariladi, qolganlari tekşirilmaydi.
? `if` qatori oxirida qaysi belgi bōlişi şart?
- ;
+ :
- .
- )
? Quyidagi kodda nima notōḡri: `if x > 5` (yangi qator) `print(x)`?
- Heç narsa
+ Ikki nuqta yōq va print surilmagan
- print ōrniga Print bōlişi kerak
> Tōḡrisi: `if x > 5:` va keyingi qatorda 4 bōş joy bilan `print(x)`.
:::
