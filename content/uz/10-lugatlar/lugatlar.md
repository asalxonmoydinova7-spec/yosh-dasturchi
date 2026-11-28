Telefoningizdagi kontaktlar kitobini eslang: siz raqamni eslab qolmaysiz — “Onam” deb qidirasiz va raqam çiqadi. Luḡat kitobida ham şunday: sōzni topasiz va uning tarjimasini ōqiysiz. Python’da bunday “nom → qiymat” boḡlanişini saqlaş uçun **luḡat (dict)** işlatiladi. Rōyxatda elementni **raqam** (indeks) bōyiça topsak, luḡatda **kalit** (nom) bōyiça topamiz.

## Nazariya

### Luḡat yaratiş

Luḡat jingalak qavslar `{ }` içida **`kalit: qiymat`** juftlari kōrinişida yoziladi:

```python
telefon = {"Onam": "90 123 45 67", "Dadam": "93 765 43 21"}
oquvchi = {"ism": "Ali", "yoş": 12, "sinf": "6-B"}
bosh = {}   # bōş luḡat
```

| Atama | Ma’nosi | Misolda |
|---|---|---|
| **Kalit (key)** | Qiymatni topiş uçun “nom” | `"ism"`, `"yoş"` |
| **Qiymat (value)** | Kalitga boḡlangan ma’lumot | `"Ali"`, `12` |
| **Juft (item)** | Kalit va qiymat birgalikda | `"ism": "Ali"` |

### Luḡatning qoidalari

1. **Kalitlar takrorlanmaydi.** Bir xil kalitga qayta qiymat bersangiz, eski qiymat almaştiriladi.
2. **Kalit ōzgarmas turda bōlişi kerak**: satr, son, `True/False` yoki kortej. Rōyxat kalit bōla olmaydi.
3. **Qiymat istalgan turda** bōlişi mumkin: son, satr, rōyxat, hatto boşqa luḡat.
4. Python 3.7 dan boşlab luḡat juftlarni **qōşilgan tartibda** saqlaydi.

### Asosiy amallar

| Amal | Nima qiladi | Misol |
|---|---|---|
| `d[kalit]` | Qiymatni oladi (kalit yōq bōlsa — `KeyError`) | `oquvchi["ism"]` → `"Ali"` |
| `d.get(kalit, standart)` | Qiymatni oladi, yōq bōlsa `standart` (yoki `None`) | `oquvchi.get("bōy", 0)` → `0` |
| `d[kalit] = qiymat` | Qōşadi yoki ōzgartiradi | `oquvchi["yoş"] = 13` |
| `del d[kalit]` | Juftni ōçiradi | `del oquvchi["sinf"]` |
| `d.pop(kalit)` | Ōçiradi va qiymatni qaytaradi | `yosh = oquvchi.pop("yoş")` |
| `kalit in d` | Kalit bormi? | `"ism" in oquvchi` → `True` |
| `len(d)` | Juftlar soni | `len(oquvchi)` → `3` |
| `d.keys()` / `d.values()` / `d.items()` | Kalitlar / qiymatlar / juftlar | `for k, v in d.items():` |

:::warning `in` faqat kalitlarni tekşiradi
`"Ali" in oquvchi` — `False`, çunki `"Ali"` — qiymat, kalit emas. Qiymatni tekşiriş uçun: `"Ali" in oquvchi.values()`.
:::

## Hayotiy misol: sōzlarni sanaş

Ōqituvçi ōquvçilardan “sevimli mevangiz qaysi?” deb sōradi va javoblarni yozib oldi. Har bir meva neça marta tilga olinganini sanaş kerak. Luḡat bu iş uçun ideal: **kalit — meva nomi, qiymat — soni**. Har bir javob uçun: meva luḡatda bōlsa, sonini 1 ga oşiramiz; bōlmasa, 1 qiymati bilan qōşamiz.

## Blok-sxema

```mermaid
flowchart TD
    A(["Boşlaş"]) --> B["javoblar rōyxati, sanoq = {}"]
    B --> C{"yana javob bormi?"}
    C -- "Yōq" --> G[/"sanoq ni çiqariş"/]
    C -- "Ha" --> D["meva = navbatdagi javob"]
    D --> E{"meva in sanoq ?"}
    E -- "Ha" --> F["sanoq[meva] += 1"]
    E -- "Yōq" --> H["sanoq[meva] = 1"]
    F --> C
    H --> C
    G --> Z(["Tugaş"])
```

## Uç tilda kod

:::tabs
```python-run
javoblar = ["olma", "banan", "olma", "uzum", "banan", "olma", "anor"]

sanoq = {}
for meva in javoblar:
    if meva in sanoq:
        sanoq[meva] += 1
    else:
        sanoq[meva] = 1

print(sanoq)
for meva, son in sanoq.items():
    print(f"{meva:6} {'█' * son} {son}")

eng_kop = max(sanoq, key=sanoq.get)
print("Eng sevimli meva:", eng_kop)
print("Nok soni:", sanoq.get("nok", 0))
```
```scratch
event: ▶ bosilganda
variables: mevalar rōyxatini tozalaş
variables: sonlar rōyxatini tozalaş
variables: i ni `1` ga tenglaş
control: (javoblar uzunligi) marta takrorlaş
  variables: meva ni (javoblar ning i-elementi) ga tenglaş
  control: agar (mevalar içida meva bormi?) bōlsa
    variables: ōrin ni (mevalar dagi meva ning ōrni) ga tenglaş
    variables: sonlar ning ōrin-elementini ((sonlar ning ōrin-elementi) + `1`) bilan almaştiriş
  control: aks holda
    variables: meva ni mevalar ga qōşiş
    variables: `1` ni sonlar ga qōşiş
  variables: i ni `1` ga ōzgartiriş
```
```cpp
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;

int main() {
    vector<string> javoblar = {"olma", "banan", "olma", "uzum", "banan", "olma", "anor"};
    map<string, int> sanoq;        // kalit: string, qiymat: int

    for (const string &meva : javoblar) {
        sanoq[meva]++;             // yōq bōlsa 0 dan boşlanadi
    }
    for (const auto &[meva, son] : sanoq) {
        cout << meva << ": " << son << endl;
    }
    cout << "Nok bormi? " << (sanoq.count("nok") ? "ha" : "yōq") << endl;
}
```
:::

:::note Scratch’da luḡat yōq
Scratch’da luḡat turi yōq, şuning uçun uni **ikkita parallel rōyxat** bilan almaştiramiz: `mevalar` (kalitlar) va `sonlar` (qiymatlar). Bir xil ōrindagi elementlar bir juftni taşkil qiladi. C++ da luḡat vazifasini `std::map` bajaradi (u kalitlarni alifbo tartibida saqlaydi).
:::

## Kodni batafsil tuşuntiriş

- `sanoq = {}` — bōş luḡat. Unga sikl davomida juftlar qōşiladi.
- `if meva in sanoq:` — bu meva avval uçraganmi? `in` luḡatda juda tez işlaydi: luḡat qança katta bōlmasin, tekşiruv deyarli bir zumda bajariladi (rōyxatda esa har bir elementni kōrib çiqiş kerak).
- `sanoq[meva] += 1` — mavjud qiymatni olib, 1 qōşib, qayta yozadi. Agar kalit bōlmasa, bu qator `KeyError` beradi — şuning uçun avval `in` bilan tekşirdik.
- `sanoq.items()` — `(kalit, qiymat)` juftlari. `for meva, son in …` ularni ikki ōzgaruvçiga ajratadi.
- `'█' * son` — satrni songa kōpaytiriş: oddiy “diagramma” çizadi.
- `max(sanoq, key=sanoq.get)` — luḡat kalitlari orasidan **qiymati eng katta** bōlganini tanlaydi.
- `sanoq.get("nok", 0)` — “nok” yōq, lekin xato ōrniga `0` qaytadi.

:::tip Qisqaroq usul
Butun `if/else` ni bitta qator bilan yoziş mumkin: `sanoq[meva] = sanoq.get(meva, 0) + 1`.
:::

### Içma-iç luḡatlar

Qiymat ōzi luḡat yoki rōyxat bōlişi mumkin — şunday qilib murakkab ma’lumotlar saqlanadi:

```python-run
sinf = {
    "Ali":   {"yoş": 12, "baholar": [5, 4, 5]},
    "Laylo": {"yoş": 11, "baholar": [5, 5, 5]},
}
print(sinf["Laylo"]["baholar"][0])
for ism, malumot in sinf.items():
    orta = sum(malumot["baholar"]) / len(malumot["baholar"])
    print(ism, malumot["yoş"], "yoş, ōrtaça:", round(orta, 2))
```

## Amaliy maşqlar

1. **Kiçik tarjimon.** 5 ta ōzbekça sōz va ularning inglizça tarjimasidan luḡat tuzing. Foydalanuvçi sōz kiritadi; tarjima bōlsa — çiqaring, bōlmasa `get()` yordamida “Bu sōz luḡatda yōq” deb javob bering. Bonus: foydalanuvçiga yangi sōz qōşiş imkonini bering.
2. **Harflar çastotasi.** Kiritilgan gapdagi har bir harf neça marta uçraşini luḡatda sanang (bōş joylarni hisobga olmang) va eng kōp uçragan harfni toping.
3. **Dōkon savatçasi.** `narxlar = {"non": 4000, "sut": 12000, "olma": 15000}` va `savat = {"non": 2, "olma": 3}` berilgan. Savatçadagi har bir mahsulot uçun `narx × miqdor` ni çiqaring va umumiy summani hisoblang. Savatda narxlar rōyxatida yōq mahsulot bōlsa, ogohlantiriş çiqaring.

:::quiz
? `d = {"a": 1, "b": 2}` bōlsa, `d["b"]` nimaga teng?
- `"b"`
+ `2`
- `1`
- `KeyError`
> Kvadrat qavs içida **kalit** yoziladi va unga boḡlangan qiymat qaytadi.
? `d = {"x": 5}` uçun `d.get("y", 0)` nima qaytaradi?
- `KeyError`
- `None`
+ `0`
- `5`
> `get()` kalit topilmasa xato bermaydi, ikkinçi argumentni (standart qiymatni) qaytaradi.
? Qaysi biri luḡat **kaliti** bōla olmaydi?
- `"ism"`
- `42`
+ `[1, 2]`
- `True`
> Kalit ōzgarmas turda bōlişi kerak. Rōyxat ōzgaruvçan, şuning uçun kalit bōla olmaydi (`TypeError`).
:::
