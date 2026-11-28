Çoy damlaydigan elektr çoynakni tasavvur qiling: unga suv quyasiz va haroratni tanlaysiz — 80° yaşil çoy uçun, 100° qora çoy uçun. Çoynak bitta, lekin **kiriş ma’lumotiga** qarab har safar boşqaça işlaydi. Funksiyalar ham xuddi şunday: **parametrlar** orqali ularga ma’lumot beramiz va bitta funksiya turli vaziyatlarda işlatiladi. Oldingi darsda parametrlar bilan qisqaça tanişgan edik, endi ularni çuqur ōrganamiz.

## Kiriş ma’lumotlari: parametr va argument

**Parametr** — funksiya ta’rifida (`def` qatorida) qavs içida yoziladigan **ōzgaruvçi nomi**. **Argument** — funksiya çaqirilganda şu parametrga beriladigan **aniq qiymat**.

```python
def salomlash(ism):        # ism — parametr
    print(f"Salom, {ism}!")

salomlash("Madina")        # "Madina" — argument
salomlash("Jasur")         # "Jasur" — argument
```

| Tuşunça | Qayerda yoziladi | Misol | Ōxşatiş |
|---|---|---|---|
| **Parametr** | `def` qatorida | `ism` | Anketadagi bōş katak “Ism: ____” |
| **Argument** | Çaqiruvda | `"Madina"` | Katakka yozilgan aniq javob |

Funksiya çaqirilganda Python argument qiymatini parametrga **nusxalab qōyadi**: `ism = "Madina"` va funksiya tanasi bajariladi. Funksiya tugagaç, `ism` ōzgaruvçisi yōqoladi — u faqat funksiya içida yaşaydi (**lokal ōzgaruvçi**).

:::warning Argumentlar soni mos bōlişi kerak
`salomlash()` (argumentsiz) yoki `salomlash("Ali", "Vali")` (ortiqça argument) — **TypeError**. Python har bir parametr uçun aniq bitta qiymat kutadi (agar standart qiymat berilmagan bōlsa).
:::

## Standart qiymatlar

Ba’zan parametr kōpinça bir xil qiymat oladi. Şunday holda unga **standart (default) qiymat** beriladi: çaqiruvda argument berilmasa, şu qiymat işlatiladi.

```python-run
def choy_damla(tur, harorat=100):
    print(f"{tur} çoy {harorat}° da damlanmoqda ☕")

choy_damla("Qora")           # harorat = 100 (standart)
choy_damla("Yaşil", 80)     # harorat = 80
choy_damla("Oq", harorat=75) # nomli argument
```

Qoidalar:

1. Standart qiymatli parametrlar **oxirida** turişi kerak: `def f(a, b=1)` — tōḡri, `def f(a=1, b)` — `SyntaxError`.
2. Standart qiymat funksiya **yaratilganda bir marta** hisoblanadi. Şuning uçun standart qiymat sifatida rōyxat (`[]`) bermang — `None` işlating.

Siz `print()` ning standart qiymatli parametrlarini allaqaçon işlatgansiz: `print("a", "b", sep="-", end="!")` — bu yerda `sep=" "` va `end="\n"` standart qiymatlardir.

## Kōp parametrli funksiyalar

Funksiya istalgança parametrga ega bōlişi mumkin. Argumentlarni ikki usulda beriş mumkin:

| Usul | Qanday işlaydi | Misol |
|---|---|---|
| **Pozitsion** | Tartib bōyiça joylanadi | `tortburchak(5, 3)` → `a=5, b=3` |
| **Nomli (keyword)** | Nom bilan beriladi, tartib muhim emas | `tortburchak(b=3, a=5)` |

```python-run
def anketa(ism, yosh, shahar="Toşkent", sinf=None):
    matn = f"{ism}, {yosh} yoş, {shahar}"
    if sinf is not None:
        matn += f", {sinf}-sinf"
    print(matn)

anketa("Ali", 12)                          # pozitsion + standartlar
anketa("Laylo", 11, "Samarqand", 5)        # hammasi pozitsion
anketa(yosh=13, ism="Sardor", sinf=7)      # nomli — tartib erkin
```

:::tip Nomli argumentlar kodni tuşunarli qiladi
`ochiq_hisob(100, True, False)` ni ōqiş qiyin. `ochiq_hisob(summa=100, sms=True, email=False)` esa ōz-ōzidan tuşunarli. Parametr kōp bōlsa, nomli argumentlardan foydalaning. Pozitsion argumentlar har doim nomlilardan **oldin** yoziladi.
:::

## Hayotiy misol: dōkondagi çegirma

Onlayn dōkon har bir mahsulot uçun yakuniy narxni hisoblaydi. Kiriş ma’lumotlari: **narx**, **soni** (odatda 1 ta) va **çegirma foizi** (odatda 0%). Bitta `yakuniy_narx` funksiyasi barça holatlarga xizmat qiladi: oddiy xarid, kōp dona va aksiya.

## Blok-sxema

```mermaid
flowchart TD
    A(["yakuniy_narx(narx, soni=1, çegirma=0)"]) --> B["jami = narx * soni"]
    B --> C{"0 <= chegirma <= 100 ?"}
    C -- "Yōq" --> D[/"Xato: çegirma notōḡri"/]
    C -- "Ha" --> E["jami = jami - jami * çegirma / 100"]
    E --> F[/"jami ni çiqariş"/]
    D --> Z(["Tugaş"])
    F --> Z
```

## Uç tilda kod

:::tabs
```python-run
def yakuniy_narx(narx, soni=1, chegirma=0):
    if not 0 <= chegirma <= 100:
        print("Xato: çegirma 0 dan 100 gaça bōlişi kerak")
        return
    jami = narx * soni
    jami = jami - jami * chegirma / 100
    print(f"{soni} dona × {narx} sōm, çegirma {chegirma}% → {jami:,.0f} sōm")

yakuniy_narx(12000)                    # 1 dona, çegirmasiz
yakuniy_narx(12000, 3)                 # 3 dona
yakuniy_narx(12000, 3, 20)             # 3 dona, 20% aksiya
yakuniy_narx(narx=50000, chegirma=10)  # nomli argumentlar
yakuniy_narx(1000, chegirma=150)       # notōḡri çegirma
```
```scratch
myblocks: yakuniy narx (narx) (soni) (çegirma) ni aniqlaş
  variables: jami ni ((narx) * (soni)) ga tenglaş
  variables: jami ni (jami - ((jami * (çegirma)) / `100`)) ga tenglaş
  looks: (`Narx: ` va jami ni birlaştiriş) ni `2` soniya de
event: ▶ bosilganda
myblocks: yakuniy narx `12000` `1` `0`
myblocks: yakuniy narx `12000` `3` `20`
```
```cpp
#include <iostream>
using namespace std;

// C++ da ham standart qiymatlar oxirgi parametrlarda bōladi
void yakuniyNarx(double narx, int soni = 1, double chegirma = 0) {
    if (chegirma < 0 || chegirma > 100) {
        cout << "Xato: çegirma notōḡri" << endl;
        return;
    }
    double jami = narx * soni;
    jami -= jami * chegirma / 100;
    cout << soni << " dona, çegirma " << chegirma << "% -> " << jami << endl;
}

int main() {
    yakuniyNarx(12000);
    yakuniyNarx(12000, 3);
    yakuniyNarx(12000, 3, 20);
}
```
:::

:::note Scratch’da parametrlar
Scratch’da “Mening bloklarim” → “Blok yaratiş” oynasida **kiriş maydonlari** (son yoki matn) qōşiladi — ular parametrlarning ōzi. Scratch’da standart qiymat va nomli argument yōq: har safar barça maydonlarni tōldiriş kerak.
:::

## Kodni batafsil tuşuntiriş

- `def yakuniy_narx(narx, soni=1, chegirma=0):` — bitta majburiy (`narx`) va ikkita standart qiymatli parametr. Majburiy parametr birinçi turibdi — bu qoida.
- `if not 0 <= chegirma <= 100:` — **kiriş ma’lumotini tekşiriş**. Yaxşi funksiya notōḡri argumentga “kōr-kōrona” işonmaydi.
- `return` (qiymatsiz) — funksiyani şu yerda tōxtatadi; keyingi qatorlar bajarilmaydi.
- `jami * chegirma / 100` — foizni hisoblaş: 36 000 ning 20% i = 7 200.
- `{jami:,.0f}` — sonni ming ajratgiç bilan, kasr qismisiz çiqaradi: `28,800`.
- `yakuniy_narx(narx=50000, chegirma=10)` — `soni` ōtkazib yuborildi, u standart `1` ni oladi. Nomli argumentlar tufayli ōrtadagi parametrni “sakrab ōtiş” mumkin.

## Amaliy maşqlar

1. **Salomlaşuv.** `salom(ism, til="uz")` funksiyasini yozing: `til` `"uz"` bōlsa “Salom”, `"ru"` bōlsa “Привет”, `"en"` bōlsa “Hello” deb ism bilan çiqarsin. Uni pozitsion va nomli argumentlar bilan 3 marta çaqiring.
2. **Tōrtburçak çizḡiç.** `tortburchak(eni, boyi, belgi="*")` funksiyasi berilgan ōlçamdagi tōrtburçakni belgilardan çizsin (masalan, 5 × 3). `belgi="#"` bilan ham sinab kōring.
3. **BMI kalkulyatori.** `bmi(vazn, boy, birlik="m")` funksiyasi tana massasi indeksini (`vazn / boy²`) çiqarsin. `birlik="sm"` bōlsa, bōyni avval metrga aylantirsin. Notōḡri (manfiy yoki nol) qiymatlar uçun xato xabarini çiqaring.

:::quiz
? `def f(a, b=5):` bōlsa, `f(2)` çaqirilganda `b` nimaga teng?
- 2
+ 5
- `None`
- Xato
> `b` uçun argument berilmadi, şuning uçun standart qiymat `5` işlatiladi.
? Qaysi ta’rif **xato**?
- `def f(a, b=1):`
- `def f(a=1, b=2):`
+ `def f(a=1, b):`
- `def f(a, b):`
> Standart qiymatli parametrlar standart qiymatsizlardan keyin turişi kerak.
? `def anketa(ism, yosh):` uçun `anketa(yosh=12, ism="Ali")` çaqiruvi qanday işlaydi?
+ Tōḡri: `ism="Ali"`, `yosh=12`
- Xato: tartib notōḡri
- `ism=12`, `yosh="Ali"`
- Faqat `yosh` beriladi
> Nomli argumentlar nom bōyiça joylanadi, ularning tartibi muhim emas.
:::
