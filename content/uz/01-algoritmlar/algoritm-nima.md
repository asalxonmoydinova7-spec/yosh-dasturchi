Har kuni ertalab siz bir xil işlarni bajarasiz: uyḡonasiz, yuvinasiz, nonuşta qilasiz, maktabga borasiz. Agar bu işlarni aralaştirib yuborsangiz — masalan, avval maktabga borib, keyin uyḡonsangiz — heç narsa çiqmaydi. Demak, **tartib muhim**. Kompyuter uçun ham xuddi şunday.

## Algoritm tuşunçasi

**Algoritm** — biror masalani yeçiş yoki natijaga erişiş uçun bajariladigan **aniq qadamlar ketma-ketligi**.

Sōz IX asrda yaşagan buyuk vatandoşimiz **Muhammad ibn Muso al-Xorazmiy** nomidan kelib çiqqan. Uning asarlari lotin tiliga tarjima qilinganda muallif ismi *“Algoritmi”* deb yozilgan. Şunday qilib, butun dunyo dasturçilari har kuni işlatadigan sōz bizning yurtdoşimiz nomi bilan boḡliq!

:::note Kundalik hayotdagi algoritmlar
Ovqat retsepti, telefonni zaryadlaş yōriqnomasi, maktabdan uyga boradigan yōl, matematikadagi ustun usulida qōşiş — bularning barçasi algoritmlardir.
:::

Quyidagi animatsiyada çoy damlaş algoritmining qadamlari aralaşib ketgan. Ularni tōḡri tartibga keltiring.

::: widget algorithm-order

## Yaxşi algoritmning xususiyatlari

Har qanday ketma-ketlik ham yaxşi algoritm bōlavermaydi. Tōḡri algoritm quyidagi xususiyatlarga ega:

| Xususiyat | Ma’nosi | Misol |
|---|---|---|
| **Aniqlik** | Har bir qadam bir xil tuşuniladi | “Biroz tuz sol” emas, “1 çoy qoşiq tuz sol” |
| **Diskretlik** | Alohida, ketma-ket qadamlarga bōlingan | 1-qadam, 2-qadam, 3-qadam… |
| **Natijaviylik** | Oxirida natijaga olib keladi | Çoy tayyor bōladi |
| **Çeklilik** | Qadamlar soni çeksiz emas | Bir kun emas, 10 daqiqada tugaydi |
| **Ommaviylik** | Ōxşaş masalalar uçun ham işlaydi | Istalgan ikki sonni qōşiş |

### Kompyuter “aqlli” emas, lekin itoatkor

Kompyuter buyruqlarni **sōzma-sōz** bajaradi. Agar siz robotga “eşikka bor” desangiz, lekin oldida devor bōlsa, u devorga urilib qoladi — çunki u aylanib ōtişni ōzi “ōylab topa” olmaydi. Şuning uçun algoritm yozuvçi — ya’ni siz — har bir qadamni oldindan ōylaşingiz kerak.

## Algoritmdan dasturgaça

**Dastur** — kompyuter tuşunadigan tilda (dasturlaş tilida) yozilgan algoritm. Masalan, “ekranga uç marta salom yoz” algoritmi turli tillarda quyidagiça kōrinadi:

:::tabs
```scratch
event: ▶ bosilganda
looks: `Salom!` de `1` soniya
looks: `Salom!` de `1` soniya
looks: `Salom!` de `1` soniya
```
```python-run
print("Salom!")
print("Salom!")
print("Salom!")
```
```cpp
#include <iostream>
int main() {
    std::cout << "Salom!\n";
    std::cout << "Salom!\n";
    std::cout << "Salom!\n";
}
```
```javascript
console.log("Salom!");
console.log("Salom!");
console.log("Salom!");
```
:::

Kōrib turganingizdek, ḡoya bir xil — faqat “yoziliş qoidalari” (sintaksis) farq qiladi. Python kodini ōzgartirib kōring: tōrtinçi qator qōşing.

## Robotni boşqariş

Algoritmik fikrlaşni maşq qilişning eng yaxşi usuli — robotni boşqariş. Tasavvur qiling, robot katakli maydonda turibdi va faqat uçta buyruqni biladi:

- **Oldinga** — bir katak oldinga yuriş;
- **Çapga buril** — joyida 90° çapga buriliş;
- **Ōngga buril** — joyida 90° ōngga buriliş.

Robot ōngga qarab turibdi, yulduz esa 2 katak ōngda va 1 katak pastda. Tōḡri algoritm: *Oldinga → Oldinga → Ōngga buril → Oldinga*. Agar burilişni unutsangiz, robot boşqa joyga borib qoladi.

:::tip Ōyin
Dars oxiridagi **“Robot yōli”** ōyinida aynan şunday masalalarni yeçasiz. Birinçi darajalar oson, keyingilari esa haqiqiy jumboq!
:::

## Maşqlar

1. Maktabdan uyga boradigan yōlingiz algoritmini kamida 6 qadamda yozing.
2. “Kartoşka qovuriş” algoritmidagi qaysi qadamlar ōrnini almaştirib bōlmaydi? Nega?
3. Quyidagi buyruq nima uçun algoritm bōla olmaydi: *“Uyni çiroyli qilib yiḡiştir”*? Uni aniq qadamlarga ajrating.
4. Python kodiga yana ikki qator qōşib, ekranga ismingiz va sinfingizni çiqaring.

:::quiz
? Algoritm nima?
- Kompyuterning içki qismi
+ Natijaga olib keluvçi aniq qadamlar ketma-ketligi
- Dasturlaş tilining nomi
- Faqat matematik formula
> Algoritm — aniq va tartiblangan qadamlar ketma-ketligi.
? “Algoritm” sōzi kimning nomidan kelib çiqqan?
- Isaak Nyuton
- Abu Ali ibn Sino
+ Muhammad al-Xorazmiy
- Mirzo Uluḡbek
> Al-Xorazmiy nomi lotinça “Algoritmi” deb yozilgan.
? Qaysi gap algoritm qadami bōla oladi?
- Biroz kutib tur
+ 3 daqiqa kut
- Yaxşilab ōyla
> Aniqlik xususiyati: qadam har doim bir xil tuşunilişi kerak.
:::
