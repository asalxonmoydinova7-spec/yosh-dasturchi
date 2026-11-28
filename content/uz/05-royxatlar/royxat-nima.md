Oldingi darsda rōyxat yaratiş va uning metodlarini ōrgandik. Endi “kapot ostiga” qaraymiz: rōyxat xotirada qanday saqlanadi, nega `b = a` deb yozganda ikkala ōzgaruvçi birga ōzgaradi va jadvalni qanday qilib **rōyxatlar rōyxati** kōrinişida saqlaş mumkin.

## Nazariya

### Rōyxat — tartiblangan va ōzgaruvçan konteyner

**Rōyxat (list)** — qiymatlarni **tartib bilan** saqlaydigan konteyner. Uning tōrt asosiy xususiyati bor:

| Xususiyat | Ma’nosi | Misol |
|---|---|---|
| **Tartiblangan** | Elementlar qōşilgan tartibda turadi | `[3, 1, 2]` va `[1, 2, 3]` — turli rōyxatlar |
| **Ōzgaruvçan (mutable)** | Yaratilgandan keyin ōzgartiriş mumkin | `a[0] = 10`, `a.append(5)` |
| **Takrorlanişga ruxsat** | Bir xil qiymat bir neça marta bōlişi mumkin | `[5, 5, 5]` |
| **Har xil tur** | Turli turdagi qiymatlar aralaş bōlişi mumkin | `["Ali", 12, True]` |

### Rōyxat vs satr

Satr ham belgilar ketma-ketligi, unda ham indeks va `len()` işlaydi. Asosiy farq: **satrni ōzgartirib bōlmaydi**, rōyxatni esa mumkin.

```python
soz = "olma"
# soz[0] = "a"     → TypeError: satr ōzgarmas
royxat = list(soz) # ['o', 'l', 'm', 'a']
royxat[0] = "a"    # ruxsat
print("".join(royxat))  # alma
```

### Ōzgaruvçi — qiymatga yopiştirilgan yorliq

Python’da ōzgaruvçi rōyxatning ōzini emas, balki unga **havolani (reference)** saqlaydi. Uni rōyxatga yopiştirilgan yorliq deb tasavvur qiling. `b = a` yozilganda yangi rōyxat yaratilmaydi — ōşa rōyxatga **ikkinçi yorliq** yopiştiriladi.

:::warning Ikki nom — bitta rōyxat
```python
a = [1, 2, 3]
b = a
b.append(4)
print(a)   # [1, 2, 3, 4] — a ham ōzgardi!
```
Mustaqil nusxa kerak bōlsa: `b = a.copy()` yoki `b = a[:]` deb yozing.
:::

### Rōyxatlar rōyxati (ikki ōlçamli rōyxat)

Rōyxat elementi boşqa rōyxat ham bōlişi mumkin. Şunday qilib **jadval** (matritsa) hosil bōladi: taşqi rōyxat — qatorlar, içki rōyxatlar — ustunlar. `jadval[1][2]` — 1-qatorning 2-ustuni (indekslar 0 dan).

## Hayotiy misol: sinf jurnali

Ōqituvçi uç ōquvçining uçta fandan baholarini saqlamoqçi. Har bir ōquvçi uçun alohida ōzgaruvçi yaratiş noqulay. Buning ōrniga **ism rōyxati** va **baholar jadvali** tuziladi: jadvalning har bir qatori — bitta ōquvçi, har bir ustuni — bitta fan. Sōng har bir ōquvçining ōrtaça bahosi hisoblanadi.

## Blok-sxema

```mermaid
flowchart TD
    A(["Boşlaş"]) --> B["ismlar va baholar jadvali"]
    B --> C["i = 0"]
    C --> D{"i < len(ismlar) ?"}
    D -- "Yōq" --> Z(["Tugaş"])
    D -- "Ha" --> E["qator = baholar[i]"]
    E --> F["orta = sum(qator) / len(qator)"]
    F --> G[/"ismlar[i] va orta ni chiqarish"/]
    G --> H["i = i + 1"]
    H --> D
```

## Uç tilda kod

:::tabs
```python-run
ismlar = ["Ali", "Laylo", "Sardor"]
#          matem. fizika ingliz
baholar = [[5, 4, 5],
           [4, 5, 5],
           [3, 4, 4]]

for i in range(len(ismlar)):
    qator = baholar[i]
    orta = sum(qator) / len(qator)
    print(f"{ismlar[i]:7} → {qator}  ōrtaça: {orta:.2f}")

print("Laylo fizikadan:", baholar[1][1])

# Havola va nusxa farqi
a = [1, 2, 3]
b = a          # bitta rōyxat, ikki nom
c = a.copy()   # mustaqil nusxa
b.append(4)
print("a =", a, " c =", c)
```
```scratch
event: ▶ bosilganda
variables: ismlar rōyxatini tozalaş
variables: `Ali` ni ismlar ga qōşiş
variables: `Laylo` ni ismlar ga qōşiş
variables: baholar rōyxatini tozalaş
variables: `5 4 5` ni baholar ga qōşiş
variables: `4 5 5` ni baholar ga qōşiş
variables: i ni `1` ga tenglaş
control: (ismlar uzunligi) marta takrorlaş
  looks: ((ismlar ning i-elementi) va `: ` va (baholar ning i-elementi) ni birlaştiriş) ni `2` soniya de
  variables: i ni `1` ga ōzgartiriş
```
```cpp
#include <iostream>
#include <vector>
#include <string>
using namespace std;

int main() {
    vector<string> ismlar = {"Ali", "Laylo", "Sardor"};
    vector<vector<int>> baholar = {{5, 4, 5}, {4, 5, 5}, {3, 4, 4}};

    for (size_t i = 0; i < ismlar.size(); i++) {
        int jami = 0;
        for (int baho : baholar[i]) jami += baho;
        double orta = (double)jami / baholar[i].size();
        cout << ismlar[i] << ": ōrtaça " << orta << endl;
    }
    cout << "Laylo fizikadan: " << baholar[1][1] << endl;

    vector<int> a = {1, 2, 3};
    vector<int> c = a;   // C++ da = nusxa oladi!
    c.push_back(4);
    cout << "a hajmi: " << a.size() << ", c hajmi: " << c.size() << endl;
}
```
:::

:::note Scratch’da ikki ōlçamli rōyxat yōq
Scratch rōyxatlari faqat bir ōlçamli. Jadvalni saqlaş uçun har bir qatorni matn kōrinişida (`"5 4 5"`) yoki har bir fan uçun alohida rōyxat (`matem`, `fizika`, …) yaratiş mumkin.
:::

## Kodni batafsil tuşuntiriş

- `baholar` — uçta içki rōyxatdan iborat taşqi rōyxat. Kodni ustun-ustun qilib yoziş jadvalni kōz bilan ōqişni osonlaştiradi; Python qavslar içidagi qator kōçişlariga e’tibor bermaydi.
- `for i in range(len(ismlar))` — indeks bōyiça sikl. Bizga bir vaqtda `ismlar[i]` va `baholar[i]` kerak, şuning uçun elementlar emas, indekslar bōyiça aylanamiz.
- `sum(qator) / len(qator)` — ōrtaça qiymat. `sum()` rōyxat elementlarini qōşadi.
- `f"{ismlar[i]:7}"` — ismni 7 belgilik joyga tekislaydi; `{orta:.2f}` — verguldan keyin 2 ta raqam.
- `baholar[1][1]` — avval `baholar[1]` (Laylo qatori `[4, 5, 5]`), keyin uning `[1]` elementi (`5`).
- `b = a` dan keyin `b.append(4)` `a` ni ham ōzgartiradi, `c = a.copy()` esa ōzgarmaydi. **Diqqat:** C++ da `vector` ni `=` bilan ōzlaştiriş aksinça **nusxa** oladi — tillar bu borada farq qiladi.

:::tip Rōyxatni tez yaratiş
`[0] * 5` → `[0, 0, 0, 0, 0]`. Rōyxat generatori: `[x * x for x in range(5)]` → `[0, 1, 4, 9, 16]`. Ikki ōlçamli jadval uçun esa `[[0] * 3 for _ in range(3)]` deb yozing — `[[0] * 3] * 3` bitta qatorni uç marta havola qilib qōyadi!
:::

## Amaliy maşqlar

1. **Havola tajribasi.** `a = [1, 2, 3]` yarating. `b = a`, `c = a[:]` deb yozing va `a[0] = 100` qiling. Uçala rōyxatni çiqaring va natijani ōz sōzlaringiz bilan tuşuntiring.
2. **Haftalik harorat jadvali.** 3 şaharning 7 kunlik haroratlarini ikki ōlçamli rōyxatda saqlang. Har bir şahar uçun eng issiq kunni (`max`) va ōrtaça haroratni çiqaring, sōng hafta davomida eng issiq bōlgan şaharni toping.
3. **Satrni rōyxatga aylantiriş.** Foydalanuvçi sōz kiritsin. Uni `list()` bilan harflar rōyxatiga aylantiring, birinçi va oxirgi harflarning ōrnini almaştiring va `"".join()` yordamida yana satrga yiḡib çiqaring (`"olma"` → `"almo"`).

:::quiz
? `a = [1, 2]`, `b = a`, `b.append(3)` dan keyin `print(a)` nima çiqaradi?
- `[1, 2]`
+ `[1, 2, 3]`
- `[3]`
- Xato
> `b = a` nusxa yaratmaydi: ikkala nom bitta rōyxatga işora qiladi.
? `m = [[1, 2], [3, 4]]` bōlsa, `m[1][0]` nimaga teng?
- 1
- 2
+ 3
- 4
> `m[1]` — ikkinçi qator `[3, 4]`, uning `[0]` elementi — `3`.
? Qaysi biri rōyxatning **mustaqil nusxasini** yaratadi?
- `b = a`
+ `b = a.copy()`
- `b == a`
- `b = [a]`
> `copy()` (yoki `a[:]`) yangi rōyxat yaratadi; `b = a` faqat ikkinçi nom beradi.
:::
