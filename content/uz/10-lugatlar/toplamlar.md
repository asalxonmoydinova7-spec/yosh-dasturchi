Maktab kutubxonasiga kun davomida 40 marta kirişdi, lekin ularning kōpçiligi bir xil ōquvçilar edi. Kutubxonaçi bugun **neçta turli ōquvçi** kelganini bilmoqçi. Yoki ikki dōst qaysi ōyinlarni **ikkalasi ham** yoqtirişini aniqlamoqçi. Bunday masalalar uçun Python’da maxsus konteyner bor — **tōplam (set)**. U matematikadagi tōplamlar kabi işlaydi: har bir element faqat **bir marta** uçraydi.

## Nazariya

### Tōplam yaratiş

Tōplam jingalak qavslar içida yoziladi, lekin luḡatdan farqli ravişda `kalit: qiymat` juftlari emas, oddiy qiymatlar bōladi:

```python
ranglar = {"qizil", "yaşil", "kōk"}
sonlar = set([1, 2, 2, 3, 3, 3])   # {1, 2, 3} — takrorlar yōqoladi
bosh = set()                       # bōş tōplam ( {} — bu bōş LUḠAT! )
```

### Tōplamning xususiyatlari

| Xususiyat | Ma’nosi |
|---|---|
| **Takrorlanmaydi** | Bir xil qiymat qōşilsa ham, faqat bitta qoladi |
| **Tartibsiz** | Elementlarning aniq ōrni yōq — **indeks işlamaydi** (`s[0]` — xato) |
| **Ōzgaruvçan** | `add()`, `remove()` bilan ōzgartiriş mumkin |
| **Tez qidiruv** | `x in s` juda tez işlaydi, hatto million element bōlsa ham |
| **Faqat ōzgarmas elementlar** | Son, satr, kortej — ha; rōyxat — yōq |

### Asosiy metodlar

| Metod | Vazifasi | Misol |
|---|---|---|
| `s.add(x)` | Element qōşadi | `ranglar.add("sariq")` |
| `s.remove(x)` | Ōçiradi (yōq bōlsa `KeyError`) | `ranglar.remove("qizil")` |
| `s.discard(x)` | Ōçiradi (yōq bōlsa jim) | `ranglar.discard("puşti")` |
| `x in s` | Bormi? | `"kōk" in ranglar` |
| `len(s)` | Elementlar soni | `len(ranglar)` |

### Tōplamlar ustida amallar

Ikki tōplam: `a = {1, 2, 3, 4}` va `b = {3, 4, 5}`.

| Amal | Belgisi | Ma’nosi | Natija |
|---|---|---|---|
| Birlaşma | <code>a &#124; b</code> | ikkalasidagi barça elementlar | `{1, 2, 3, 4, 5}` |
| Kesişma | `a & b` | ikkalasida ham bor | `{3, 4}` |
| Ayirma | `a - b` | `a` da bor, `b` da yōq | `{1, 2}` |
| Simmetrik ayirma | `a ^ b` | faqat bittasida bor | `{1, 2, 5}` |
| Qism tōplam | `a <= b` | `a` ning hammasi `b` da bormi? | `False` |

```mermaid
flowchart LR
    subgraph A["a = {1, 2, 3, 4}"]
        A1["1, 2 — faqat a da: a - b"]
        AB["3, 4 — ikkalasida: a & b"]
    end
    subgraph B["b = {3, 4, 5}"]
        B1["5 — faqat b da: b - a"]
    end
    AB --- B1
```

## Hayotiy misol: ikki dōstning ōyinlari

Ali va Laylo yoqtirgan kompyuter ōyinlari rōyxatini yozişdi (ba’zi ōyinlarni ikki marta yozib qōyişdi). Biz aniqlaymiz:

- ikkalasi ham yoqtiradigan ōyinlar (birga ōynaş uçun);
- faqat Ali yoqtiradigan ōyinlar (Laylo’ga tavsiya qiliş uçun);
- jami neçta turli ōyin tilga olingan.

## Blok-sxema

```mermaid
flowchart TD
    A(["Boşlaş"]) --> B["ali_royxat, laylo_royxat — takrorlar bilan"]
    B --> C["ali = set(ali_royxat), laylo = set(laylo_royxat)"]
    C --> D["birga = ali & laylo"]
    D --> E{"birga bōşmi?"}
    E -- "Ha" --> F[/"Umumiy ōyin yōq"/]
    E -- "Yōq" --> G[/"Birga ōynang: birga"/]
    F --> H[/"Tavsiya: ali - laylo, jami: len(ali | laylo)"/]
    G --> H
    H --> Z(["Tugaş"])
```

## Uç tilda kod

:::tabs
```python-run
ali_royxat = ["Minecraft", "Şaxmat", "Tetris", "Minecraft", "Futbol"]
laylo_royxat = ["Şaxmat", "Sudoku", "Minecraft", "Sudoku"]

ali = set(ali_royxat)
laylo = set(laylo_royxat)
print("Ali:", len(ali_royxat), "ta yozuv →", len(ali), "ta turli ōyin")

birga = ali & laylo
if birga:
    print("Birga ōynang:", sorted(birga))
else:
    print("Umumiy ōyin yōq")

print("Laylo’ga tavsiya:", sorted(ali - laylo))
print("Ali’ga tavsiya:", sorted(laylo - ali))
print("Jami turli ōyinlar:", len(ali | laylo))
print("Faqat bittasi yoqtiradi:", sorted(ali ^ laylo))

laylo.add("Tetris")
print("Endi birga:", sorted(ali & laylo))
```
```scratch
event: ▶ bosilganda
variables: turli rōyxatini tozalaş
variables: i ni `1` ga tenglaş
control: (yozuvlar uzunligi) marta takrorlaş
  control: agar (turli içida (yozuvlar ning i-elementi) bormi?) emas bōlsa
    variables: (yozuvlar ning i-elementi) ni turli ga qōşiş
  variables: i ni `1` ga ōzgartiriş
looks: (`Turli ōyinlar soni: ` va (turli uzunligi) ni birlaştiriş) de
```
```cpp
#include <iostream>
#include <set>
#include <string>
#include <algorithm>
#include <iterator>
using namespace std;

int main() {
    set<string> ali = {"Minecraft", "Şaxmat", "Tetris", "Minecraft", "Futbol"};
    set<string> laylo = {"Şaxmat", "Sudoku", "Minecraft", "Sudoku"};
    cout << "Ali: " << ali.size() << " ta turli ōyin" << endl;   // 4

    set<string> birga;
    set_intersection(ali.begin(), ali.end(), laylo.begin(), laylo.end(),
                     inserter(birga, birga.begin()));
    cout << "Birga ōynang: ";
    for (const string &oyin : birga) cout << oyin << " ";
    cout << endl;

    cout << "Sudoku Alida bormi? " << (ali.count("Sudoku") ? "ha" : "yōq") << endl;
}
```
:::

:::note Boşqa tillarda tōplam
Scratch’da tōplam yōq: rōyxatga element qōşişdan oldin `… içida … bormi?` bilan tekşirib, takrorlarni ōzimiz çetlab ōtamiz. C++ da `std::set` bor — u takrorlarni ōzi olib taşlaydi va elementlarni tartiblab saqlaydi; kesişma va birlaşma uçun `set_intersection`, `set_union` funksiyalari işlatiladi.
:::

## Kodni batafsil tuşuntiriş

- `set(ali_royxat)` — rōyxatni tōplamga aylantiradi; ikkinçi “Minecraft” yōqoladi. Şuning uçun 5 ta yozuvdan 4 ta turli ōyin qoladi. Bu — takrorlarni olib taşlaşning eng qisqa usuli.
- `ali & laylo` — kesişma: ikkalasida ham bor ōyinlar.
- `if birga:` — bōş tōplam `False`, bōş bōlmagani `True` hisoblanadi; `len(birga) > 0` deb yoziş şart emas.
- `sorted(birga)` — tōplam tartibsiz, çiroyli çiqariş uçun uni alifbo tartibidagi **rōyxatga** aylantiramiz.
- `ali - laylo` va `laylo - ali` — ayirma tartibga boḡliq: natijalar turliça!
- `ali | laylo` — birlaşma; `len()` jami turli ōyinlar sonini beradi.
- `ali ^ laylo` — simmetrik ayirma: faqat bittasi yoqtiradigan ōyinlar.
- `laylo.add("Tetris")` — tōplam ōzgaruvçan, qōşilgandan keyin kesişma ham ōzgaradi.

:::warning Bōş tōplam
`s = {}` — bu bōş **luḡat**, tōplam emas! Bōş tōplam faqat `set()` bilan yaratiladi. Şuningdek, tōplamda `s[0]` kabi indeks işlamaydi — kerak bōlsa, avval `list(s)` yoki `sorted(s)` qiling.
:::

:::tip Qaçon qaysi konteyner?
**Rōyxat** — tartib muhim va takrorlar bōlişi mumkin (navbat, baholar). **Luḡat** — qiymatni nom bōyiça topiş kerak (telefon kitobi). **Tōplam** — faqat “bormi-yōqmi” va takrorlanmaslik muhim (taşrif buyuruvçilar, teglar).
:::

## Amaliy maşqlar

1. **Noyob sōzlar.** Foydalanuvçi gap kiritsin. Gapdagi sōzlarni (`lower()` va `split()` bilan) tōplamga yiḡing va neçta **turli** sōz borligini, şuningdek ularni alifbo tartibida çiqaring.
2. **Tōgaraklar.** `shaxmat = {"Ali", "Laylo", "Sardor", "Dilnoza"}` va `futbol = {"Sardor", "Bekzod", "Ali", "Jasur"}`. Ikkala tōgarakka ham qatnaşadiganlarni, faqat şaxmatga qatnaşadiganlarni, kamida bitta tōgarakka qatnaşadiganlar sonini va faqat bitta tōgarakka qatnaşadiganlarni toping.
3. **Lotereya tekşiruvi.** Yutuqli raqamlar tōplami `{7, 13, 21, 34, 42}`. Foydalanuvçi 5 ta raqam kiritadi. Neçta raqami mos kelganini kesişma yordamida toping va mos kelgan raqamlarni çiqaring. Foydalanuvçi bir raqamni ikki marta kiritsa, “raqamlar takrorlanmasin” deb ogohlantiring (maslahat: `len(set(...))` bilan soliştiring).

:::quiz
? `len({1, 2, 2, 3, 3, 3})` nimaga teng?
- 6
+ 3
- 1
- Xato
> Tōplamda takrorlar saqlanmaydi: faqat 1, 2, 3 qoladi.
? `{1, 2, 3} & {2, 3, 4}` nima qaytaradi?
- `{1, 2, 3, 4}`
+ `{2, 3}`
- `{1, 4}`
- `{1}`
> `&` — kesişma: ikkala tōplamda ham bor elementlar.
? Bōş tōplam qanday yaratiladi?
- `s = {}`
- `s = []`
+ `s = set()`
- `s = ()`
> `{}` bōş luḡat yaratadi; bōş tōplam uçun faqat `set()` işlatiladi.
:::
