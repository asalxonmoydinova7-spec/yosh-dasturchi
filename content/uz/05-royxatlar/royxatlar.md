Sinfingizdagi 30 nafar ōquvçining baholarini saqlaş kerak bōlsa, 30 ta ōzgaruvçi yaratasizmi: `baho1`, `baho2`, … `baho30`? Bu juda noqulay. Buning ōrniga barça baholarni bitta **rōyxat**da saqlaş mumkin.

## Rōyxat yaratiş

**Rōyxat (list)** — bir neçta qiymatni tartib bilan saqlaydigan konteyner. U kvadrat qavslar `[ ]` içida, vergul bilan yoziladi.

```python-run
mevalar = ["olma", "nok", "uzum"]
baholar = [5, 4, 5, 3, 5]
aralash = ["Ali", 12, True, 1.55]
bosh = []
print(mevalar)
print(len(baholar), "ta baho")
```

`len()` funksiyasi rōyxatdagi elementlar sonini qaytaradi.

## Indekslar

Rōyxatdagi har bir elementning ōz tartib raqami — **indeksi** bor. Eng muhim qoida: **indeks 0 dan boşlanadi**.

Quyidagi animatsiyada rōyxat bilan tajriba qiling: element qōşing, olib taşlang, saralang va indeks orqali qiymat oling.

::: widget list-visual

```python-run
mevalar = ["olma", "nok", "uzum", "banan"]
print(mevalar[0])    # birinçi
print(mevalar[2])    # uçinçi
print(mevalar[-1])   # oxirgi
mevalar[1] = "anor"  # ōzgartiriş
print(mevalar)
```

:::warning IndexError
4 ta elementli rōyxatda indekslar 0, 1, 2, 3. `mevalar[4]` deb murojaat qilsangiz, `IndexError` xatosi çiqadi.
:::

## Rōyxat metodlari

| Metod | Vazifasi | Misol |
|---|---|---|
| `append(x)` | Oxiriga qōşadi | `mevalar.append("anor")` |
| `insert(i, x)` | i-ōringa qōşadi | `mevalar.insert(0, "behi")` |
| `pop()` | Oxirgisini olib taşlaydi va qaytaradi | `oxirgi = mevalar.pop()` |
| `remove(x)` | Birinçi x ni ōçiradi | `mevalar.remove("nok")` |
| `sort()` | Tartiblaydi | `baholar.sort()` |
| `reverse()` | Teskari aylantiradi | `baholar.reverse()` |
| `x in rōyxat` | Bormi? (True/False) | `"olma" in mevalar` |

## Rōyxat va sikl

Rōyxatlar sikllar bilan ayniqsa kuçli. `for` har bir elementni navbat bilan oladi:

:::tabs
```python-run
baholar = [5, 4, 5, 3, 5, 4]
jami = 0
for baho in baholar:
    jami += baho
print("Ōrtaça baho:", round(jami / len(baholar), 2))
print("Eng yuqori:", max(baholar), "Eng past:", min(baholar))
```
```scratch
event: ▶ bosilganda
variables: baholar rōyxatini tozalaş
variables: `5` ni baholar ga qōşiş
variables: `4` ni baholar ga qōşiş
variables: jami ni `0` ga tenglaş
variables: i ni `1` ga tenglaş
control: baholar uzunligi marta takrorlaş
  variables: jami ni (baholar ning i-elementi) ga ōzgartiriş
  variables: i ni `1` ga ōzgartiriş
looks: jami / baholar uzunligi de
```
```cpp
#include <iostream>
#include <vector>
int main() {
    std::vector<int> baholar = {5, 4, 5, 3, 5, 4};
    int jami = 0;
    for (int baho : baholar) jami += baho;
    std::cout << "Ōrtaça: " << (double)jami / baholar.size();
}
```
```javascript
const baholar = [5, 4, 5, 3, 5, 4];
let jami = 0;
for (const baho of baholar) jami += baho;
console.log("Ōrtaça:", jami / baholar.length);
```
:::

:::note Scratch’da indeks 1 dan boşlanadi
Scratch rōyxatlarida birinçi element 1-ōrinda, Python, C++ va JavaScript’da esa 0-ōrinda turadi. Tillar orasida ōtişda buni yodda tuting!
:::

## Kesmalar (slicing)

Rōyxatning bir qismini oliş uçun `[boshi:oxiri]` yoziladi (oxiri kirmaydi):

```python-run
sonlar = [10, 20, 30, 40, 50, 60]
print(sonlar[1:4])   # [20, 30, 40]
print(sonlar[:3])    # birinçi uçtasi
print(sonlar[3:])    # 3-indeksdan oxirigaça
print(sonlar[::-1])  # teskari tartibda
```

## Maşqlar

1. 5 ta dōstingiz ismidan rōyxat tuzing va har birini “Salom, …!” deb çiqaring.
2. Foydalanuvçi 5 ta son kiritsin — ularni rōyxatga yiḡib, eng kattasini va ōrtaçasini toping.
3. `[3, 8, 1, 9, 4]` rōyxatidan faqat juft sonlarni yangi rōyxatga kōçiring.
4. Rōyxatda `"olma"` bor-yōqligini `in` bilan tekşiring va natijaga qarab xabar çiqaring.

:::quiz
? `ranglar = ["qizil", "yaşil", "kōk"]` bōlsa, `ranglar[1]` nima?
- qizil
+ yaşil
- kōk
- Xato
> Indeks 0 dan boşlanadi: 0 — qizil, 1 — yaşil.
? Rōyxat oxiriga element qōşuvçi metod qaysi?
+ append()
- insert()
- add()
- push()
? `[5, 2, 8][-1]` nimaga teng?
- 5
- 2
+ 8
- Xato
> Manfiy indeks oxiridan sanaydi: -1 — oxirgi element.
:::
