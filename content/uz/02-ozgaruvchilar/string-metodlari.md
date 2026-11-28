Telefoningizda kontakt qidirganda “ali” deb yozsangiz ham, “ALI” yoki “Ali” topiladi. Rōyxatdan ōtişda ismingiz oldidagi ortiqça bōş joylar ōz-ōzidan olib taşlanadi. Bularning barçasi **string metodlari** yordamida bajariladi. Bu darsda matn bilan işlaşning eng foydali “asboblari”ni ōrganamiz.

## Satr (string) nima?

**Satr (str)** — belgilar ketma-ketligi: harflar, raqamlar, bōş joy va boşqa belgilar. Python’da satr qōştirnoq `"..."` yoki bittalik tirnoq `'...'` içida yoziladi.

Satrning har bir belgisi ōz **indeksiga** ega va indeks, xuddi rōyxatlardagi kabi, **0 dan** boşlanadi:

| Belgi | P | y | t | h | o | n |
|---|---|---|---|---|---|---|
| Indeks | 0 | 1 | 2 | 3 | 4 | 5 |
| Manfiy indeks | -6 | -5 | -4 | -3 | -2 | -1 |

### Metod nima?

**Metod** — ma’lum bir turdagi qiymatga “biriktirilgan” funksiya. U nuqta orqali çaqiriladi: `qiymat.metod()`. Masalan, `"salom".upper()` — “salom” satrining `upper` metodini çaqiriş.

:::warning Satr ōzgarmaydi!
Python’da satrlar **ōzgarmas (immutable)**. `ism.upper()` asl `ism` ni ōzgartirmaydi — u **yangi satr** qaytaradi. Natijani saqlaş uçun uni ōzgaruvçiga yozing: `ism = ism.upper()`.
:::

## Eng kōp işlatiladigan metodlar

| Metod | Vazifasi | Misol | Natija |
|---|---|---|---|
| `upper()` | Hammasini katta harfga | `"salom".upper()` | `"SALOM"` |
| `lower()` | Hammasini kiçik harfga | `"SaLoM".lower()` | `"salom"` |
| `capitalize()` | Birinçi harfni katta qiladi | `"ali".capitalize()` | `"Ali"` |
| `title()` | Har bir sōz boşini katta qiladi | `"ali valiyev".title()` | `"Ali Valiyev"` |
| `strip()` | Boşi va oxiridagi bōş joylarni olib taşlaydi | `"  hi  ".strip()` | `"hi"` |
| `replace(a, b)` | `a` ni `b` ga almaştiradi | `"olma".replace("o", "a")` | `"alma"` |
| `split(x)` | `x` bōyiça bōlib, rōyxat qaytaradi | `"a,b,c".split(",")` | `["a", "b", "c"]` |
| `x.join(rōyxat)` | Rōyxatni `x` bilan birlaştiradi | `"-".join(["a", "b"])` | `"a-b"` |
| `find(x)` | `x` ning indeksini topadi (yōq bōlsa `-1`) | `"salom".find("l")` | `2` |
| `count(x)` | `x` neça marta uçraşini sanaydi | `"banana".count("a")` | `3` |
| `startswith(x)` | `x` bilan boşlanadimi? | `"+998".startswith("+")` | `True` |
| `isdigit()` | Faqat raqamlardanmi? | `"2024".isdigit()` | `True` |

Bundan taşqari ikki muhim funksiya va amal bor: `len(satr)` — belgilar soni, `x in satr` — `x` satr içida bormi.

## Hayotiy misol: login tozalaş

Foydalanuvçi rōyxatdan ōtayotib loginini `"  Ali_2012  "` deb yozdi. Sayt uni quyidagiça “tozalaydi”:

1. Boşidagi va oxiridagi bōş joylarni olib taşlaydi → `"Ali_2012"`.
2. Kiçik harflarga ōtkazadi → `"ali_2012"` (şunda “Ali” va “ali” bir xil login hisoblanadi).
3. Uzunligini tekşiradi: 4 tadan kam bōlsa — xato.
4. Içida bōş joy bōlmasligi kerak.

## Blok-sxema

```mermaid
flowchart TD
    A(["Boşlaş"]) --> B[/"login ni kiritiş"/]
    B --> C["login = login.strip().lower()"]
    C --> D{"len(login) >= 4 ?"}
    D -- "Yōq" --> E[/"Juda qisqa!"/]
    D -- "Ha" --> F{"bōş joy bormi?"}
    F -- "Ha" --> G[/"Bōş joy bōlmasin!"/]
    F -- "Yōq" --> H[/"Login qabul qilindi"/]
    E --> Z(["Tugaş"])
    G --> Z
    H --> Z
```

## Uç tilda kod

:::tabs
```python-run
login = "  Ali_2012  "
login = login.strip().lower()
print("Tozalangan login:", login)
print("Uzunligi:", len(login))

if len(login) < 4:
    print("Juda qisqa!")
elif " " in login:
    print("Bōş joy bōlmasin!")
else:
    print("Login qabul qilindi ✅")

ism = "ali valiyev"
print(ism.title())
print(ism.upper())
print(ism.replace("ali", "vali"))
print("a".join(["b", "n", "n"]))
print("olma,nok,uzum".split(","))
```
```scratch
event: ▶ bosilganda
sensing: `Loginingizni kiriting` deb sōraş va kutiş
variables: login ni (javob) ga tenglaş
control: agar (login uzunligi) < `4` bōlsa
  looks: `Juda qisqa!` de
control: aks holda
  control: agar (login içida ` ` bormi?) bōlsa
    looks: `Bōş joy bōlmasin!` de
  control: aks holda
    looks: (`Qabul qilindi: ` va login ni birlaştiriş) de
```
```cpp
#include <iostream>
#include <string>
#include <cctype>
using namespace std;

int main() {
    string login = "  Ali_2012  ";
    // strip(): boşi va oxiridagi bōş joylarni olib taşlaş
    size_t boshi = login.find_first_not_of(' ');
    size_t oxiri = login.find_last_not_of(' ');
    login = login.substr(boshi, oxiri - boshi + 1);
    // lower(): har bir harfni kiçik qiliş
    for (char &c : login) c = tolower(c);

    cout << "Tozalangan login: " << login << endl;
    if (login.length() < 4) cout << "Juda qisqa!";
    else if (login.find(' ') != string::npos) cout << "Bōş joy bōlmasin!";
    else cout << "Login qabul qilindi";
}
```
:::

:::note Scratch’da satrlar
Scratch’da tayyor `upper()` yoki `strip()` bloklari yōq, ammo **Operatorlar** bōlimida `uzunligi`, `… ning 1-harfi`, `… va … ni birlaştiriş` hamda `… içida … bormi?` bloklari bor. Qolgan metodlarni ular yordamida sikl orqali yasaş mumkin.
:::

## Kodni batafsil tuşuntiriş

- `login.strip().lower()` — bu **metodlar zanjiri**. Avval `strip()` işlaydi va yangi satr qaytaradi, sōng şu yangi satrning `lower()` metodi çaqiriladi. Zanjir çapdan ōngga bajariladi.
- `len(login)` — metod emas, **funksiya**: u satrni qavs içida qabul qiladi. Bōş joylar ham belgi hisoblanadi, şuning uçun `strip()` dan oldin va keyin uzunlik farq qiladi.
- `" " in login` — `in` operatori `True` yoki `False` qaytaradi, şuning uçun uni tōḡridan-tōḡri `if` içida işlatiş qulay.
- `ism.replace("ali", "vali")` — barça mos kelgan joylarni almaştiradi. Asl `ism` ōzgarmay qoladi.
- `"a".join(["b", "n", "n"])` — rōyxat elementlari orasiga `"a"` qōyadi: `"banan"`. `join` — `split` ning teskarisi.
- C++ da `string` sinfida `strip` yoki `lower` yōq, şuning uçun `find_first_not_of`, `substr` va `tolower` yordamida qōlda yozamiz. Python metodlari aynan şunday işni biz uçun bajaradi.

### Kesiş (slicing) satrlarda ham işlaydi

```python-run
soz = "dasturlaş"
print(soz[0])      # d — birinçi harf
print(soz[-1])     # h — oxirgi harf
print(soz[0:6])    # dastur
print(soz[::-1])   # teskari: hsalrutsad
```

:::tip f-string — eng qulay formatlaş
Ōzgaruvçilarni matnga qōşiş uçun satr oldiga `f` qōying: `f"Salom, {ism}! Sen {yosh} yoşdasan."` Jingalak qavs içidagi ifoda hisoblanib, matnga qōyiladi.
:::

## Amaliy maşqlar

1. **Ism formatlaş.** Foydalanuvçidan ism va familiyani kiçik harflarda kiriting (masalan, `"ali valiyev"`). Uni `title()` bilan `"Ali Valiyev"` kōrinişiga keltiring va `f"Xuş kelibsiz, {ism}!"` deb çiqaring.
2. **Unli harflarni sanaş.** Kiritilgan gapdagi unli harflar (`a, e, i, o, u`) sonini toping. Maslahat: gapni `lower()` qiling va har bir unli uçun `count()` dan foydalaning.
3. **Palindrom tekşiruvi.** Sōz oldidan ham, orqasidan ham bir xil ōqiladimi (`"kiyik"`, `"non"`)? `strip()`, `lower()` va `[::-1]` yordamida tekşiring va natijani `True`/`False` kōrinişida çiqaring.

:::quiz
? `"  Salom  ".strip()` natijasi nima?
- `"  Salom"`
+ `"Salom"`
- `"Salom  "`
- `"salom"`
> `strip()` satrning boşi va oxiridagi bōş joylarni olib taşlaydi, harflarga tegmaydi.
? `ism = "ali"` va `ism.upper()` bajarilgandan keyin `print(ism)` nima çiqaradi?
+ `ali`
- `ALI`
- `Ali`
- Xato
> Satrlar ōzgarmas: `upper()` yangi satr qaytaradi. Saqlaş uçun `ism = ism.upper()` deb yoziş kerak.
? `"olma,nok,uzum".split(",")` nima qaytaradi?
- `"olma nok uzum"`
- `("olma", "nok", "uzum")`
+ `["olma", "nok", "uzum"]`
- `3`
> `split()` satrni bōlib, bōlaklardan iborat **rōyxat** qaytaradi.
:::
