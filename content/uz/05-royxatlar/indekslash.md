Avtobus bekatidagi tablo navbatdagi avtobusni kōrsatadi, pleyer esa pleylistning oxirgi qōşiḡini yoki “dastlabki uçtasini” tez topadi. Bularning barçasi **indekslaş** — elementga uning ōrni (raqami) bōyiça murojaat qiliş. Bu darsda indekslarning barça turlarini, **kesmalar (slicing)** ni va eng kōp uçraydigan xatolarni çuqur ōrganamiz.

## Nazariya

### Musbat va manfiy indekslar

Har bir elementning ikkita “manzili” bor: boşidan sanalgan **musbat** indeks (0 dan) va oxiridan sanalgan **manfiy** indeks (−1 dan).

| Element | `"A"` | `"B"` | `"C"` | `"D"` | `"E"` |
|---|---|---|---|---|---|
| Musbat indeks | 0 | 1 | 2 | 3 | 4 |
| Manfiy indeks | −5 | −4 | −3 | −2 | −1 |

Formula: `a[-k]` bu `a[len(a) - k]` bilan bir xil. Oxirgi element har doim `a[-1]`, rōyxat uzunligi qanday bōlişidan qat’i nazar.

:::warning IndexError
5 ta elementli rōyxatda ruxsat etilgan indekslar: `0 … 4` va `−5 … −1`. `a[5]` yoki `a[-6]` — **IndexError: list index out of range**. Eng kōp uçraydigan sabab: `a[len(a)]` deb yoziş (tōḡrisi `a[len(a) - 1]` yoki `a[-1]`).
:::

### Indeks bilan ōzgartiriş

Rōyxat ōzgaruvçan bōlgani uçun indeks orqali qiymatni almaştiriş mumkin: `a[2] = "Z"`. Ikki elementni joyini almaştiriş Python’da bitta qatorda: `a[0], a[-1] = a[-1], a[0]`.

### Kesmalar: `a[boshi:oxiri:qadam]`

Kesma rōyxatning bir qismidan **yangi rōyxat** yaratadi.

| Qism | Ma’nosi | Yozilmasa |
|---|---|---|
| `boshi` | Qaysi indeksdan boşlanadi (kiradi) | boşidan |
| `oxiri` | Qaysi indeksgaça (**kirmaydi**) | oxirigaça |
| `qadam` | Neçta-neçtadan sakraydi | 1 |

| Kesma | `a = ["A","B","C","D","E"]` uçun natija |
|---|---|
| `a[1:4]` | `["B", "C", "D"]` |
| `a[:2]` | `["A", "B"]` — dastlabki ikkitasi |
| `a[-2:]` | `["D", "E"]` — oxirgi ikkitasi |
| `a[::2]` | `["A", "C", "E"]` — bittadan sakrab |
| `a[::-1]` | `["E", "D", "C", "B", "A"]` — teskari |
| `a[:]` | tōliq nusxa |

:::tip Kesma xato bermaydi
Indeks çegaradan çiqsa xato beradi, kesma esa yōq: `a[2:100]` şunçaki oxirigaça bōlgan qismni qaytaradi, `a[10:20]` esa bōş rōyxat `[]`.
:::

### Indeksni topiş va `enumerate`

- `a.index(x)` — `x` qiymatining **birinçi** indeksini qaytaradi (yōq bōlsa `ValueError`).
- `enumerate(a)` — siklda element bilan birga uning indeksini ham beradi: `for i, x in enumerate(a):`.

Quyidagi animatsiyada indekslar bilan tajriba qiling:

::: widget list-visual

## Hayotiy misol: musiqa pleylisti

Pleylistda 7 ta qōşiq bor. Pleyer: hozir çalinayotgan qōşiqni (indeks bōyiça), keyingi qōşiqni (oxiriga yetganda yana boşiga qaytib), “oxirgi 3 ta qōşilgan”ni va “teskari tartib”ni kōrsatişi kerak.

## Blok-sxema

```mermaid
flowchart TD
    A(["Boşlaş"]) --> B["pleylist, hozirgi = 5"]
    B --> C[/"pleylist[hozirgi] — hozir çalinmoqda"/]
    C --> D["keyingi = hozirgi + 1"]
    D --> E{"keyingi == len(pleylist) ?"}
    E -- "Ha" --> F["keyingi = 0 — boşiga qaytiş"]
    E -- "Yōq" --> G[/"pleylist[keyingi] — keyingi qōşiq"/]
    F --> G
    G --> H[/"pleylist[-3:] — oxirgi uçtasi"/]
    H --> Z(["Tugaş"])
```

## Uç tilda kod

:::tabs
```python-run
pleylist = ["Yulduz", "Bahor", "Daryo", "Şamol", "Toḡ", "Osmon", "Dengiz"]
hozirgi = 5

print("Hozir:", pleylist[hozirgi])
keyingi = (hozirgi + 1) % len(pleylist)   # oxiridan keyin boşiga
print("Keyingi:", pleylist[keyingi])
print("Birinchi:", pleylist[0], "| Oxirgi:", pleylist[-1])
print("Oxirgi uçtasi:", pleylist[-3:])
print("Juft ōrindagilar:", pleylist[::2])
print("Teskari:", pleylist[::-1])
print("'Daryo' indeksi:", pleylist.index("Daryo"))

for raqam, nom in enumerate(pleylist, start=1):
    belgi = "▶" if raqam - 1 == hozirgi else " "
    print(belgi, raqam, nom)
```
```scratch
event: ▶ bosilganda
variables: pleylist rōyxatini tozalaş
variables: `Yulduz` ni pleylist ga qōşiş
variables: `Bahor` ni pleylist ga qōşiş
variables: `Daryo` ni pleylist ga qōşiş
variables: hozirgi ni `3` ga tenglaş
looks: (`Hozir: ` va (pleylist ning hozirgi-elementi) ni birlaştiriş) ni `2` soniya de
variables: hozirgi ni `1` ga ōzgartiriş
control: agar (hozirgi) > (pleylist uzunligi) bōlsa
  variables: hozirgi ni `1` ga tenglaş
looks: (`Keyingi: ` va (pleylist ning hozirgi-elementi) ni birlaştiriş) de
```
```cpp
#include <iostream>
#include <vector>
#include <string>
using namespace std;

int main() {
    vector<string> pleylist = {"Yulduz", "Bahor", "Daryo", "Şamol", "Tog'", "Osmon", "Dengiz"};
    int hozirgi = 5;
    int n = pleylist.size();

    cout << "Hozir: " << pleylist[hozirgi] << endl;
    cout << "Keyingi: " << pleylist[(hozirgi + 1) % n] << endl;
    cout << "Oxirgi: " << pleylist[n - 1] << endl;   // C++ da -1 indeks yōq!

    cout << "Oxirgi uçtasi: ";
    for (int i = n - 3; i < n; i++) cout << pleylist[i] << " ";
    cout << endl << "Teskari: ";
    for (int i = n - 1; i >= 0; i--) cout << pleylist[i] << " ";
    cout << endl;
}
```
:::

:::note Tillar orasida indekslar
Python va C++ da indeks **0** dan, Scratch’da **1** dan boşlanadi. Manfiy indeks va kesmalar faqat Python’da bor: C++ da `pleylist[n - 1]` deb yoziladi, kesma ōrniga sikl işlatiladi. C++ da çegaradan çiqiş xato bermasdan “axlat” qiymat qaytarişi mumkin — şuning uçun `pleylist.at(i)` xavfsizroq.
:::

## Kodni batafsil tuşuntiriş

- `(hozirgi + 1) % len(pleylist)` — `%` (qoldiq) amali indeksni “aylantiradi”: 6 + 1 = 7, 7 % 7 = 0 — oxirgi qōşiqdan keyin birinçisiga qaytamiz. Bu usul aylanma navbatlarda (ōyinçilar navbati, slayd-şou) juda kōp işlatiladi.
- `pleylist[-3:]` — “oxiridan 3-elementdan oxirigaça”. Pleylist qança uzun bōlmasin, doim oxirgi uçtasini beradi.
- `pleylist[::2]` — boşi va oxiri yozilmagan, qadam 2: indekslari 0, 2, 4, 6 bōlgan elementlar.
- `pleylist[::-1]` — manfiy qadam oxiridan boşiga qarab yuradi. Asl rōyxat ōzgarmaydi (`reverse()` dan farqli).
- `enumerate(pleylist, start=1)` — har qadamda `(raqam, nom)` juftini beradi. `start=1` odamlar uçun qulay raqamlaşni boşlaydi, lekin haqiqiy indeks hamon `raqam - 1`.
- `"▶" if … else " "` — qisqa şart (ternar ifoda): hozirgi qōşiq oldiga belgi qōyadi.

## Amaliy maşqlar

1. **Indeks detektivi.** `a = [10, 20, 30, 40, 50, 60]` uçun avval qoḡozda javob yozing, sōng kod bilan tekşiring: `a[2]`, `a[-2]`, `a[1:4]`, `a[:3]`, `a[3:]`, `a[::3]`, `a[-1:-4:-1]`. Qaysi birida xato qildingiz va nega?
2. **Aylanma navbat.** 4 ōyinçi ismi rōyxatda. 10 ta yuriş uçun kimning navbati ekanini `%` yordamida çiqaring: `1-yuriş: Ali`, `2-yuriş: Laylo`, … 5-yurişda yana birinçi ōyinçi bōlişi kerak.
3. **Rōyxatni ikkiga bōliş va almaştiriş.** Juft uzunlikdagi rōyxatni kesmalar yordamida ikki teng yarimga bōling va yarimlarning ōrnini almaştiring: `[1, 2, 3, 4, 5, 6]` → `[4, 5, 6, 1, 2, 3]`. Sōng birinçi va oxirgi elementlarni bitta qatorda almaştiring.

:::quiz
? `a = [3, 6, 9, 12, 15]` bōlsa, `a[-2]` nimaga teng?
- 6
+ 12
- 15
- IndexError
> −1 — oxirgi (15), −2 — oxiridan ikkinçi (12).
? `a = [0, 1, 2, 3, 4, 5]` uçun `a[1:4]` nima qaytaradi?
- `[1, 2, 3, 4]`
+ `[1, 2, 3]`
- `[0, 1, 2, 3]`
- `[2, 3, 4]`
> `oxiri` indeksi kesmaga **kirmaydi**: 1, 2, 3-indekslar olinadi.
? 4 ta elementli rōyxatda qaysi murojaat `IndexError` beradi?
- `a[-4]`
- `a[3]`
+ `a[4]`
- `a[1:10]`
> Ruxsat etilgan indekslar 0…3 va −4…−1. Kesma (`a[1:10]`) esa çegaradan çiqsa ham xato bermaydi.
:::
