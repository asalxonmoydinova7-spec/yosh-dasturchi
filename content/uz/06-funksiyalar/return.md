Kalkulyatorda `25 × 4` ni hisoblasangiz, ekranda `100` çiqadi — va siz bu natijani keyingi amalda işlatişingiz mumkin: `+ 50 =`. Agar kalkulyator natijani faqat **kōrsatib**, keyin ōçirib yuborganida edi, undan foydalaniş juda qiyin bōlardi. Funksiyalarda ham şunday: `print` natijani faqat kōrsatadi, `return` esa uni **qaytarib beradi** — keyin uni saqlaş, boşqa hisobda işlatiş yoki boşqa funksiyaga uzatiş mumkin.

## print va return farqi

Bu ikki buyruq kōpinça adaştiriladi, çunki ikkalasida ham ekranda nimadir “kōrinadi”. Aslida ular butunlay boşqa iş qiladi:

| | `print(x)` | `return x` |
|---|---|---|
| Nima qiladi | `x` ni **ekranga çiqaradi** | `x` ni **çaqirgan joyga qaytaradi** |
| Kim uçun | Foydalanuvçi (inson) uçun | Dastur (kod) uçun |
| Funksiyani tōxtatadimi | Yōq, keyingi qatorlar bajariladi | **Ha**, funksiya darhol tugaydi |
| Natijani işlatiş mumkinmi | Yōq — u faqat matn | Ha — ōzgaruvçiga saqlaş, hisoblaş |
| Funksiya qaytaradi | `None` (agar `return` bōlmasa) | `x` |

```python-run
def kvadrat_print(n):
    print(n * n)

def kvadrat_return(n):
    return n * n

a = kvadrat_print(4)     # ekranda 16 çiqadi, lekin...
b = kvadrat_return(4)    # ekranda heç narsa çiqmaydi
print("a =", a)          # a = None
print("b =", b)          # b = 16
print("b + 1 =", b + 1)  # natija bilan hisoblaş mumkin
```

:::warning return dan keyingi kod bajarilmaydi
```python
def f():
    return 1
    print("Bu heç qaçon çiqmaydi")
```
`return` funksiyani **darhol** tugatadi. Uni şart içida işlatib, funksiyadan “erta çiqiş” mumkin.
:::

### Bir neçta return

Funksiyada bir neçta `return` bōlişi mumkin — qaysi biriga birinçi yetilsa, ōşa işlaydi:

```python-run
def belgi(n):
    if n > 0:
        return "musbat"
    if n < 0:
        return "manfiy"
    return "nol"

print(belgi(5), belgi(-3), belgi(0))
```

## Natijani ōzgaruvçiga saqlaş

`return` qilingan qiymat bilan oddiy qiymat kabi işlaş mumkin:

1. **Ōzgaruvçiga saqlaş:** `maydon = tortburchak(5, 3)`
2. **Ifodada işlatiş:** `jami = narx(2) + narx(5)`
3. **Şartda işlatiş:** `if juftmi(n):`
4. **Boşqa funksiyaga uzatiş:** `print(kvadrat(kvadrat(2)))` — içkaridan taşqariga hisoblanadi.

### Bir neçta qiymat qaytariş

Python’da vergul bilan bir neçta qiymat qaytariş mumkin — ular **kortej (tuple)** bōlib qaytadi va darhol bir neçta ōzgaruvçiga ajratiladi:

```python-run
def min_max(sonlar):
    return min(sonlar), max(sonlar)

kichik, katta = min_max([7, 2, 9, 4])
print("Eng kiçik:", kichik, "| Eng katta:", katta)
```

:::tip Yaxşi funksiya — “sof” funksiya
Hisoblovçi funksiyalar natijani `return` qilsin, çiqarişni esa çaqirgan kod hal qilsin. Şunda bitta funksiyani ekranga çiqariş, faylga yoziş yoki boşqa hisobda işlatiş uçun qayta foydalaniş mumkin.
:::

## Hayotiy misol: çorak bahosi

Ōqituvçi har bir ōquvçining baholaridan **ōrtaça ball** çiqaradi, sōng uni **çorak bahosiga** aylantiradi: 4.5 va undan yuqori — “5”, 3.5 va undan yuqori — “4”, 2.5 dan — “3”, aks holda “2”. Ikki funksiya kerak: `ortacha()` son qaytaradi, `chorak_bahosi()` şu sonni qabul qilib baho qaytaradi. Ular `return` orqali “zanjir” bōlib ulanadi.

## Blok-sxema

```mermaid
flowchart TD
    A(["Boşlaş"]) --> B["baholar = [5, 4, 5, 3, 5]"]
    B --> C["orta = ortacha(baholar)"]
    C --> D["chorak_bahosi(orta)"]
    D --> E{"orta >= 4.5 ?"}
    E -- "Ha" --> F["return 5"]
    E -- "Yōq" --> G{"orta >= 3.5 ?"}
    G -- "Ha" --> H["return 4"]
    G -- "Yōq" --> I{"orta >= 2.5 ?"}
    I -- "Ha" --> J["return 3"]
    I -- "Yōq" --> K["return 2"]
    F --> L[/"baho ni çiqariş"/]
    H --> L
    J --> L
    K --> L
    L --> Z(["Tugaş"])
```

## Uç tilda kod

:::tabs
```python-run
def ortacha(baholar):
    return sum(baholar) / len(baholar)

def chorak_bahosi(ball):
    if ball >= 4.5:
        return 5
    if ball >= 3.5:
        return 4
    if ball >= 2.5:
        return 3
    return 2

jurnal = {
    "Ali": [5, 4, 5, 3, 5],
    "Laylo": [5, 5, 5, 4, 5],
    "Sardor": [3, 4, 3, 3, 2],
}
for ism, baholar in jurnal.items():
    orta = ortacha(baholar)          # natija ōzgaruvçiga saqlandi
    baho = chorak_bahosi(orta)       # va boşqa funksiyaga uzatildi
    print(f"{ism:7} ōrtaça {orta:.1f} → çorak bahosi: {baho}")

sinf_ortacha = ortacha([chorak_bahosi(ortacha(b)) for b in jurnal.values()])
print("Sinfning ōrtaça çorak bahosi:", round(sinf_ortacha, 2))
```
```scratch
myblocks: çorak bahosi (ball) ni aniqlaş
  control: agar ((ball) > `4.4`) bōlsa
    variables: natija ni `5` ga tenglaş
  control: aks holda
    control: agar ((ball) > `3.4`) bōlsa
      variables: natija ni `4` ga tenglaş
    control: aks holda
      variables: natija ni `3` ga tenglaş
event: ▶ bosilganda
myblocks: çorak bahosi `4.6`
looks: (`Baho: ` va natija ni birlaştiriş) de
```
```cpp
#include <iostream>
#include <vector>
using namespace std;

double ortacha(const vector<int> &baholar) {
    int jami = 0;
    for (int b : baholar) jami += b;
    return (double)jami / baholar.size();
}

int chorakBahosi(double ball) {
    if (ball >= 4.5) return 5;
    if (ball >= 3.5) return 4;
    if (ball >= 2.5) return 3;
    return 2;
}

int main() {
    vector<int> ali = {5, 4, 5, 3, 5};
    double orta = ortacha(ali);
    cout << "Ali: ōrtaça " << orta << " -> baho " << chorakBahosi(orta) << endl;
}
```
:::

:::note Scratch bloklari qiymat qaytarmaydi
Scratch’dagi “Mening bloklarim” `return` qila olmaydi. Şuning uçun natija umumiy ōzgaruvçiga (`natija`) yoziladi va çaqiruvdan keyin ōqiladi. C++ da esa funksiya nomidan oldin qaytariladigan tur yoziladi: `double`, `int`; heç narsa qaytarmasa — `void`.
:::

## Kodni batafsil tuşuntiriş

- `ortacha()` faqat **hisoblaydi va qaytaradi** — u heç narsa çiqarmaydi. Şuning uçun uni ham ōquvçi, ham butun sinf ōrtaçasi uçun qayta işlatdik.
- `chorak_bahosi()` dagi bir neçta `return` — har bir şart bajarilganda funksiya darhol tugaydi, şuning uçun `elif` yoziş şart emas.
- Oxirgi `return 2` — heç bir şart bajarilmasa işlaydigan “zaxira” javob. U bōlmasa, funksiya `None` qaytargan bōlardi.
- `orta = ortacha(baholar)` — natijani ōzgaruvçiga **saqladik**, çunki u ikki joyda kerak: çiqarişda va `chorak_bahosi()` ga uzatişda. Bir marta hisoblab, kōp marta işlatamiz.
- `chorak_bahosi(ortacha(b))` — içma-iç çaqiruv: avval içkaridagi funksiya işlaydi, uning natijasi taşqi funksiyaga argument bōladi.
- `[ ... for b in jurnal.values()]` — har bir ōquvçi uçun çorak bahosidan rōyxat; uning ōrtaçasi ham `ortacha()` bilan hisoblanadi.

## Amaliy maşqlar

1. **print → return.** Quyidagi funksiyani `return` işlatadigan qilib qayta yozing va uning natijasidan foydalanib, uçta aylana yuzlari yiḡindisini toping: `def yuza(r): print(3.14 * r * r)`.
2. **Eng uzun sōz.** `eng_uzun(gap)` funksiyasi gapdagi eng uzun sōzni **qaytarsin**. Uning natijasini ōzgaruvçiga saqlang va sōz uzunligi bilan birga çiqaring.
3. **Harorat konvertori.** `selsiy_farengeyt(c)` va `farengeyt_selsiy(f)` funksiyalarini yozing (`F = C × 9/5 + 32`). Ikkalasini ketma-ket çaqirib (`farengeyt_selsiy(selsiy_farengeyt(25))`), boşlanḡiç qiymat qaytişini tekşiring.

:::quiz
? `def f(): print(5)` bōlsa, `x = f()` dan keyin `x` nimaga teng?
- 5
+ `None`
- `"5"`
- Xato
> `print` qiymatni faqat ekranga çiqaradi; `return` bōlmagani uçun funksiya `None` qaytaradi.
? `return` bajarilgandan keyin funksiyadagi qolgan qatorlar bilan nima bōladi?
- Bajariladi
+ Bajarilmaydi — funksiya tugaydi
- Faqat `print` lar bajariladi
- Xato çiqadi
> `return` funksiyani darhol tugatadi va qiymatni çaqirgan joyga qaytaradi.
? `def ikki(x): return x * 2` bōlsa, `ikki(ikki(3)) + 1` nimaga teng?
- 7
- 12
+ 13
- 10
> Avval `ikki(3) = 6`, keyin `ikki(6) = 12`, oxirida `12 + 1 = 13`.
:::
