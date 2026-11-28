Soatga qarang: minut mili bir marta tōliq aylanganda soat mili bir qadam siljiydi. Ya’ni har bir soat içida 60 ta minut “aylanadi”. Dasturlaşda ham şunday: bir sikl **içida** boşqa sikl işlaşi mumkin. Bunday tuzilma **içma-iç sikl** deyiladi. Kōpaytiriş jadvali, şaxmat taxtasi, kinozal ōrindiqlari — bularning barçasi içma-iç sikl bilan çiziladi.

## Nazariya

### Içma-iç sikl qanday işlaydi?

```python
for i in range(3):        # taşqi sikl
    for j in range(4):    # içki sikl
        print(i, j)
```

Qoidasi oddiy: **taşqi siklning har bir qadamida içki sikl boşidan oxirigaça tōliq işlaydi.** Yuqoridagi misolda taşqi sikl 3 marta, içki sikl esa har safar 4 marta aylanadi. Demak, `print` jami **3 × 4 = 12** marta bajariladi.

| `i` (taşqi) | `j` (içki) qiymatlari |
|---|---|
| 0 | 0, 1, 2, 3 |
| 1 | 0, 1, 2, 3 |
| 2 | 0, 1, 2, 3 |

:::tip Jadval kabi ōylang
Taşqi sikl — **qatorlar**, içki sikl — **ustunlar**. `i` qator raqami, `j` ustun raqami deb tasavvur qilsangiz, içma-iç sikl jadvalni çapdan ōngga, yuqoridan pastga tōldirib çiqadi.
:::

### `break` — siklni tōxtatiş

`break` buyruḡi **ōzi turgan eng yaqin siklni** darhol tugatadi. Dastur sikldan keyingi qatorga ōtadi. Içki sikldagi `break` taşqi siklni tōxtatmaydi!

### `continue` — keyingi qadamga ōtiş

`continue` joriy qadamning qolgan qismini taşlab, siklning **keyingi qadamiga** ōtadi. Sikl tōxtamaydi.

| Buyruq | Nima qiladi | Hayotiy ōxşatiş |
|---|---|---|
| `break` | Siklni butunlay tugatadi | Qidirgan kitobingizni topdingiz — javonni kōrişni tōxtatasiz |
| `continue` | Faqat şu qadamni ōtkazib yuboradi | Yoqmagan qōşiqni ōtkazib, keyingisini tinglaysiz |

### `for … else`

Python’da siklga `else` qōşiş mumkin: u sikl **`break` siz** oxirigaça yetib kelgandagina bajariladi. Bu “topilmadi” holatini yoziş uçun juda qulay.

## Hayotiy misol: kinozalda bōş joy qidiriş

Kinozalda 4 qator, har qatorda 6 ta ōrindiq bor. Ba’zi joylar band. Kassir **birinçi bōş joyni** topişi kerak: 1-qatorni çapdan ōngga kōradi, keyin 2-qatorni va hokazo. Bōş joy topilişi bilan qidiruv **tōxtaydi** (`break`). Ta’mirlanayotgan 3-qator esa umuman tekşirilmaydi (`continue`).

## Blok-sxema

```mermaid
flowchart TD
    A(["Boşlaş"]) --> B["qator = 1"]
    B --> C{"qator <= 4 ?"}
    C -- "Yōq" --> N[/"Bōş joy yōq"/]
    C -- "Ha" --> D{"qator ta’mirdami?"}
    D -- "Ha: continue" --> M["qator = qator + 1"]
    D -- "Yōq" --> E["joy = 1"]
    E --> F{"joy <= 6 ?"}
    F -- "Yōq" --> M
    F -- "Ha" --> G{"joy bōşmi?"}
    G -- "Ha: break" --> H[/"Topildi: qator, joy"/]
    G -- "Yōq" --> I["joy = joy + 1"]
    I --> F
    M --> C
    H --> Z(["Tugaş"])
    N --> Z
```

## Uç tilda kod

Avval klassik misol — kōpaytiriş jadvali, sōng kinozal:

:::tabs
```python-run
# 1) Kōpaytiriş jadvali (1–5)
for i in range(1, 6):
    for j in range(1, 6):
        print(f"{i * j:3}", end=" ")
    print()   # qator tugadi — yangi qatorga ōtamiz

# 2) Kinozalda birinçi bōş joy (0 — bōş, 1 — band)
zal = [
    [1, 1, 1, 1, 1, 1],
    [1, 1, 1, 1, 1, 1],
    [0, 0, 0, 0, 0, 0],   # 3-qator ta’mirda
    [1, 1, 0, 1, 0, 1],
]
tamirda = 3
topildi = False
for qator in range(1, 5):
    if qator == tamirda:
        continue
    for joy in range(1, 7):
        if zal[qator - 1][joy - 1] == 0:
            print(f"Bōş joy: {qator}-qator, {joy}-ōrin")
            topildi = True
            break
    if topildi:
        break
else:
    print("Bōş joy yōq")
```
```scratch
event: ▶ bosilganda
variables: i ni `1` ga tenglaş
control: `5` marta takrorlaş
  variables: j ni `1` ga tenglaş
  variables: qator ni (bōş) ga tenglaş
  control: `5` marta takrorlaş
    variables: qator ni (qator va (i * j) va ` ` ni birlaştiriş) ga tenglaş
    variables: j ni `1` ga ōzgartiriş
  looks: qator ni `1` soniya de
  variables: i ni `1` ga ōzgartiriş
```
```cpp
#include <iostream>
#include <iomanip>
using namespace std;

int main() {
    // Kōpaytiriş jadvali
    for (int i = 1; i <= 5; i++) {
        for (int j = 1; j <= 5; j++) {
            cout << setw(3) << i * j << " ";
        }
        cout << endl;
    }

    // Kinozal: birinçi bōş joy
    int zal[4][6] = {{1,1,1,1,1,1}, {1,1,1,1,1,1}, {0,0,0,0,0,0}, {1,1,0,1,0,1}};
    bool topildi = false;
    for (int qator = 1; qator <= 4 && !topildi; qator++) {
        if (qator == 3) continue;          // ta'mirda
        for (int joy = 1; joy <= 6; joy++) {
            if (zal[qator - 1][joy - 1] == 0) {
                cout << "Bōş joy: " << qator << "-qator, " << joy << "-ōrin" << endl;
                topildi = true;
                break;                      // faqat içki siklni tōxtatadi
            }
        }
    }
}
```
:::

:::note Scratch’da break yōq
Scratch’da `break` bloki yōq. Uning ōrniga `… bōlgunça takrorlaş` blokidan foydalaniladi: `topildi = ha bōlgunça takrorlaş`. Butun dasturni tōxtatiş uçun esa `hammasini tōxtatiş` bloki bor.
:::

## Kodni batafsil tuşuntiriş

- `print(f"{i * j:3}", end=" ")` — `:3` sonni 3 belgilik joyga tekislaydi, şunda ustunlar çiroyli turadi. `end=" "` yangi qatorga ōtmaslikni bildiradi.
- Içki sikldan keyingi bōş `print()` — har bir qator tugaganda yangi qatorga ōtiş. U **taşqi** sikl içida, lekin **içki** sikldan taşqarida turibdi (çekinişga qarang!).
- `zal` — **rōyxatlar rōyxati** (ikki ōlçamli jadval). `zal[qator - 1][joy - 1]` — avval qatorni, keyin şu qatordagi ōrinni oladi. `- 1` kerak, çunki indeks 0 dan boşlanadi, odamlar esa 1 dan sanaydi.
- `continue` — 3-qatorga kelganda içki sikl umuman işga tuşmaydi, darhol 4-qatorga ōtiladi.
- Içki `break` faqat ōrindiqlar siklini tōxtatadi. Qatorlar siklini ham tōxtatiş uçun `topildi` **bayroq (flag)** ōzgaruvçisi va taşqi sikldagi ikkinçi `break` kerak.
- `for … else` — taşqi sikl `break` siz tugasa (heç joy topilmasa), `else` qismi “Bōş joy yōq” deb çiqaradi.

:::warning Tezlikka e’tibor bering
Içma-iç sikllar iş hajmini kōpaytiradi: 1000 × 1000 = **1 000 000** qadam! Içki siklda oḡir amallar bajarmang va keraksiz qadamlarni `break` yoki `continue` bilan qisqartiring.
:::

## Amaliy maşqlar

1. **Yulduzça uçburçak.** `n` kiritilsin va içma-iç sikl yordamida `n` qatorli uçburçak çizing: 1-qatorda 1 ta `*`, 2-qatorda 2 ta va hokazo. Keyin uni teskari (pastga torayuvçi) kōrinişda ham çizing.
2. **Tub sonlar.** 2 dan 50 gaça bōlgan barça tub sonlarni çiqaring. Har bir son uçun içki siklda bōluvçilarni tekşiring; bōluvçi topilişi bilan `break` qiling va `for … else` yordamida faqat tub sonlarni çop eting.
3. **Juftliklar.** `[1, 2, 3, 4, 5]` rōyxatidan yiḡindisi `6` ga teng bōlgan barça juftliklarni toping (`(1, 5)`, `(2, 4)`). Bir xil juftlik ikki marta çiqmasligi va son ōzi bilan juftlanmasligi uçun içki siklni `range(i + 1, …)` dan boşlang.

:::quiz
? `for i in range(3):` içida `for j in range(5):` bōlsa, içki sikl tanasi jami neça marta bajariladi?
- 5
- 8
+ 15
- 3
> Taşqi siklning har bir qadamida içki sikl tōliq işlaydi: 3 × 5 = 15.
? Içki sikl içidagi `break` nimani tōxtatadi?
+ Faqat içki siklni
- Faqat taşqi siklni
- Ikkala siklni
- Butun dasturni
> `break` faqat ōzi turgan eng yaqin siklni tugatadi; taşqi sikl davom etadi.
? `for x in range(5): if x == 2: continue; print(x)` nimalarni çiqaradi?
- 0 1
+ 0 1 3 4
- 2
- 0 1 2 3 4
> `x == 2` bōlganda `continue` faqat şu qadamni ōtkazib yuboradi, sikl 3 va 4 bilan davom etadi.
:::
