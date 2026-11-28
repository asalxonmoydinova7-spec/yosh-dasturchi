Kinoteatr kassasida çipta narxi bir neçta şartga boḡliq: tomoşabin neça yoşda, bugun dam oliş kunimi, ōquvçi guvohnomasi bormi. Bitta `if` bunday vaziyatga yetmaydi: şartlarni **birlaştiriş**, bir-birining **içiga joylaş** yoki kōp variantni **tartibli tanlaş** kerak bōladi. Bu darsda aynan şu usullarni ōrganamiz.

## Nazariya: şartlarni birlaştiriş

Oldingi darsda `and`, `or` va `not` bilan tanişdik. Endi ularni murakkab ifodalarda qōllaymiz.

| Amal | Ma’nosi | Qaçon `True`? | Misol |
|---|---|---|---|
| `A and B` | va | ikkalasi ham `True` bōlsa | `yosh >= 7 and yosh <= 18` |
| `A or B` | yoki | kamida bittasi `True` bōlsa | `kun == "şanba" or kun == "yakşanba"` |
| `not A` | emas | `A` `False` bōlsa | `not yomgir` |

### Bajariliş tartibi

Python avval taqqoslaşlarni (`<`, `==`, …), keyin `not`, sōng `and`, eng oxirida `or` ni hisoblaydi. Şubha bōlsa — **qavs qōying**: `(a or b) and c` va `a or (b and c)` turli natija beradi.

:::tip Qisqa yozuv
Python’da oraliqni matematikadagidek yoziş mumkin: `7 <= yosh <= 18` — bu `yosh >= 7 and yosh <= 18` bilan bir xil.
:::

### Içma-iç şartlar

Bir `if` içida yana `if` yoziş mumkin. Içki şart **faqat taşqi şart bajarilganda** tekşiriladi. Çekiniş (4 ta bōş joy) qaysi `if` qaysi blokka tegişli ekanini kōrsatadi.

### Qisqa tutaşuv (short-circuit)

`and` da birinçi qism `False` bōlsa, ikkinçi qism umuman tekşirilmaydi; `or` da esa birinçi qism `True` bōlsa. Bu xatolardan saqlaydi: `b != 0 and a / b > 2` — `b` nol bōlsa, bōliş bajarilmaydi.

### `match-case` — kōp variantdan tanlaş

Bitta ōzgaruvçini kōp qiymat bilan soliştirişda uzun `elif` zanjiri ōrniga `match` işlatiş mumkin (Python 3.10+):

```python
match kun:
    case "şanba" | "yakşanba":
        print("Dam oliş kuni")
    case "juma":
        print("Qisqa kun")
    case _:
        print("Iş kuni")
```

`|` — “yoki”, `_` — “boşqa har qanday holat” (xuddi `else`).

## Hayotiy misol: kino çiptasi narxi

Kinoteatr qoidalari:

- 6 yoşgaça bolalar — **bepul**;
- 7–18 yoş — **15 000** sōm, lekin ōquvçi guvohnomasi bōlsa **10 000** sōm;
- kattalar — **30 000** sōm, dam oliş kunlari esa **35 000** sōm.

## Blok-sxema

```mermaid
flowchart TD
    A(["Boşlaş"]) --> B[/"yoş, kun, guvohnoma"/]
    B --> C{"yosh <= 6 ?"}
    C -- "Ha" --> D["narx = 0"]
    C -- "Yōq" --> E{"7 <= yosh <= 18 ?"}
    E -- "Ha" --> F{"guvohnoma bormi?"}
    F -- "Ha" --> G["narx = 10 000"]
    F -- "Yōq" --> H["narx = 15 000"]
    E -- "Yōq" --> I{"şanba yoki yakşanba?"}
    I -- "Ha" --> J["narx = 35 000"]
    I -- "Yōq" --> K["narx = 30 000"]
    D --> L[/"narx ni çiqariş"/]
    G --> L
    H --> L
    J --> L
    K --> L
    L --> Z(["Tugaş"])
```

## Uç tilda kod

:::tabs
```python-run
yosh = 14
kun = "şanba"
guvohnoma = True

if yosh <= 6:
    narx = 0
elif 7 <= yosh <= 18:
    if guvohnoma:
        narx = 10000
    else:
        narx = 15000
else:
    if kun == "şanba" or kun == "yakşanba":
        narx = 35000
    else:
        narx = 30000

print("Çipta narxi:", narx, "sōm")

match kun:
    case "şanba" | "yakşanba":
        print("Bugun dam oliş kuni — zal gavjum bōladi!")
    case _:
        print("Iş kuni — zal bōşroq.")
```
```scratch
event: ▶ bosilganda
sensing: `Yoşingiz?` deb sōraş va kutiş
variables: yoş ni (javob) ga tenglaş
control: agar (yoş) < `7` bōlsa
  variables: narx ni `0` ga tenglaş
control: aks holda
  control: agar ((yoş) < `19`) bōlsa
    control: agar (guvohnoma = `ha`) bōlsa
      variables: narx ni `10000` ga tenglaş
    control: aks holda
      variables: narx ni `15000` ga tenglaş
  control: aks holda
    control: agar ((kun = `şanba`) yoki (kun = `yakşanba`)) bōlsa
      variables: narx ni `35000` ga tenglaş
    control: aks holda
      variables: narx ni `30000` ga tenglaş
looks: (`Narx: ` va narx ni birlaştiriş) de
```
```cpp
#include <iostream>
#include <string>
using namespace std;

int main() {
    int yosh = 14;
    string kun = "şanba";
    bool guvohnoma = true;
    int narx;

    if (yosh <= 6) {
        narx = 0;
    } else if (yosh >= 7 && yosh <= 18) {
        narx = guvohnoma ? 10000 : 15000;
    } else if (kun == "şanba" || kun == "yakşanba") {
        narx = 35000;
    } else {
        narx = 30000;
    }
    cout << "Çipta narxi: " << narx << " sōm" << endl;
}
```
:::

:::note Tillar orasidagi farq
Python’dagi `and`, `or`, `not` C++ da `&&`, `||`, `!` bilan yoziladi. Scratch’da esa ular yaşil **Operatorlar** bōlimidagi `va`, `yoki`, `emas` bloklari. C++ dagi `şart ? a : b` — Python’dagi `a if şart else b` ning ōxşaşi.
:::

## Kodni batafsil tuşuntiriş

- `if yosh <= 6` — birinçi tekşiruv. U bajarilsa, qolgan `elif` va `else` qismlariga **umuman qaralmaydi**.
- `elif 7 <= yosh <= 18` — qōş taqqoslaş. Bu yerga faqat `yosh > 6` bōlganda kelinadi, şuning uçun `7 <=` qismini yozmasa ham bōlardi — lekin aniq yoziş kodni ōqişni osonlaştiradi.
- Içki `if guvohnoma:` — `guvohnoma` allaqaçon `True`/`False` qiymatga ega, uni `== True` bilan soliştiriş şart emas.
- `kun == "şanba" or kun == "yakşanba"` — har ikki tomonda tōliq taqqoslaş bōlişi kerak. `kun == "şanba" or "yakşanba"` deb yoziş **xato**: ikkinçi qism har doim `True` bōlib qoladi!
- `match kun:` — `kun` qiymati navbatma-navbat har bir `case` bilan soliştiriladi. Birinçi mos kelgani bajariladi va `match` tugaydi.

:::warning Keng tarqalgan xato
`if x == 1 or 2:` — bu “x 1 ga yoki 2 ga teng” degani **emas**. Python uni `(x == 1) or 2` deb tuşunadi va `2` doim rost bōlgani uçun şart har doim bajariladi. Tōḡrisi: `if x == 1 or x == 2:` yoki `if x in (1, 2):`.
:::

## Amaliy maşqlar

1. **Kabisa yili.** Yil kabisa bōladi, agar u 4 ga bōlinsa va 100 ga bōlinmasa, **yoki** 400 ga bōlinsa. Kiritilgan yil kabisa ekanini bitta murakkab şart bilan aniqlang (`2024` → kabisa, `1900` → emas, `2000` → kabisa).
2. **Uçburçak turi.** Uçta tomon uzunligi kiritiladi. Avval uçburçak mavjudligini tekşiring (har qanday ikki tomon yiḡindisi uçinçisidan katta), sōng içma-iç şartlar bilan teng tomonli, teng yonli yoki turli tomonli ekanini aniqlang.
3. **Kalkulyator `match` bilan.** Ikki son va amal belgisi (`+`, `-`, `*`, `/`) kiritilsin. `match` yordamida natijani hisoblang; `/` holatida bōluvçi nol bōlsa, “Nolga bōlib bōlmaydi” deb çiqaring; noma’lum belgi uçun `case _` işlating.

:::quiz
? `x = 5` bōlsa, `x > 3 and x < 10` nimaga teng?
+ `True`
- `False`
- `5`
- Xato
> Ikkala şart ham bajariladi: 5 > 3 va 5 < 10, şuning uçun `and` natijasi `True`.
? `not (3 > 1 or 2 > 5)` qiymati qanday?
- `True`
+ `False`
- `None`
- Xato
> Qavs içidagi `3 > 1 or 2 > 5` — `True`, `not True` esa `False`.
? `match` içidagi `case _:` nimani bildiradi?
- Bōş satrni
- Pastki çiziq belgisini
+ Boşqa barça holatlarni (xuddi `else`)
- Xatoni
> `_` — “istalgan qiymat” namunasi. Oldingi `case` larning heç biri mos kelmasa, şu blok bajariladi.
:::
