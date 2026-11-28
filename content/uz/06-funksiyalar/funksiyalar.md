Siz allaqaçon kōplab funksiyalardan foydalandingiz: `print()`, `input()`, `len()`, `range()`. Ularni Python yaratuvçilari yozib qōygan. Endi esa **ōz funksiyalaringizni** yaratişni ōrganasiz.

## Funksiya nima?

**Funksiya** — nom berilgan va kerak bōlganda çaqiriladigan kod bōlagi. Uni **maşina** deb tasavvur qiling: unga biror narsa berasiz (kiriş), u işlaydi va natija qaytaradi (çiqiş).

::: widget function-machine

Funksiyalar nima uçun kerak?

- **Takrorlanmaslik.** Bir xil kodni 10 joyda yoziş ōrniga, uni bir marta funksiyaga joylab, 10 marta çaqirasiz.
- **Tartib.** Katta dastur kiçik, tuşunarli qismlarga bōlinadi.
- **Oson tuzatiş.** Xato bitta joyda tuzatiladi — hamma joyda tōḡrilanadi.

## Funksiya yaratiş: def

```python-run
def salomlash():
    print("Assalomu alaykum!")
    print("Darsga xuş kelibsiz!")

salomlash()
salomlash()
```

1. `def` sōzi (ingliz. *define* — aniqlaş) funksiya yaratilayotganini bildiradi.
2. Keyin funksiya nomi va qavslar `()`, oxirida ikki nuqta `:`.
3. Funksiya tanasi 4 bōş joy bilan suriladi.
4. Funksiya yaratilganda **bajarilmaydi** — faqat nomi bilan **çaqirilganda** işlaydi.

## Parametrlar

Funksiyaga ma’lumot uzatiş uçun qavs içida **parametrlar** yoziladi:

```python-run
def salomlash(ism, sinf):
    print("Salom,", ism + "!", sinf, "sinf ōquvçisi")

salomlash("Madina", 7)
salomlash("Jasur", 9)
```

Çaqirişda berilgan qiymatlar (`"Madina"`, `7`) **argumentlar** deyiladi. Ular tartib bōyiça parametrlarga joylanadi.

## return — natija qaytariş

`print()` natijani faqat ekranga çiqaradi. `return` esa natijani **çaqirgan joyga qaytaradi** — uni ōzgaruvçiga saqlaş yoki boşqa hisob-kitobda işlatiş mumkin.

:::tabs
```python-run
def kvadrat(n):
    return n * n

a = kvadrat(4)
b = kvadrat(3)
print(a + b)
print(kvadrat(kvadrat(2)))
```
```scratch
myblocks: kvadrat (n) ni aniqlaş
  variables: natija ni (n * n) ga tenglaş
event: ▶ bosilganda
myblocks: kvadrat `4`
looks: natija de
```
```cpp
#include <iostream>
int kvadrat(int n) {
    return n * n;
}
int main() {
    std::cout << kvadrat(4) + kvadrat(3);
}
```
```javascript
function kvadrat(n) {
  return n * n;
}
console.log(kvadrat(4) + kvadrat(3));
```
:::

:::note Scratch’da “Mening bloklarim”
Scratch’dagi puşti rangli “Mening bloklarim” bōlimi — bu funksiyalarning ōzi. Lekin Scratch bloklari qiymat qaytara olmaydi, şuning uçun natijani ōzgaruvçiga yozişga tōḡri keladi.
:::

### return bōlmasa nima bōladi?

```python-run
def qosh(a, b):
    a + b          # return yōq!

natija = qosh(2, 3)
print(natija)
```

`None` çiqdi — bu “heç narsa” degani. Natija hisoblangan, lekin qaytarilmagan. `return a + b` deb tuzating.

## Standart qiymatli parametrlar

```python-run
def daraja(asos, korsatkich=2):
    return asos ** korsatkich

print(daraja(5))      # 25 — kōrsatkiç standart 2
print(daraja(2, 10))  # 1024
```

## Lokal ōzgaruvçilar

Funksiya içida yaratilgan ōzgaruvçilar faqat **funksiya içida** yaşaydi. Funksiya tugagaç, ular yōqoladi:

```python-run
def hisobla():
    ichki = 100
    print("Ichkarida:", ichki)

hisobla()
print(ichki)   # xato: taşqarida bu nom yōq
```

## Maşqlar

1. `perimetr(a, b)` funksiyasini yozing — tōrtburçak perimetrini qaytarsin.
2. `juftmi(n)` funksiyasi son juft bōlsa `True`, aks holda `False` qaytarsin.
3. `eng_katta(royxat)` funksiyasi rōyxatdagi eng katta sonni qaytarsin (`max()` siz, sikl bilan).
4. `baho(ball)` funksiyasi 0–100 ballni 2–5 bahoga aylantirsin (3-bobdagi kodni funksiyaga joylang).

:::quiz
? Funksiya yaratiş uçun qaysi kalit sōz işlatiladi?
- function
+ def
- func
- create
? `return` nima qiladi?
- Ekranga çiqaradi
+ Natijani funksiya çaqirilgan joyga qaytaradi
- Dasturni tōxtatadi
> `print` ekranga çiqaradi, `return` esa qiymatni qaytaradi — uni keyin işlatiş mumkin.
? `def f(x): return x + 1` bōlsa, `f(f(3))` nimaga teng?
- 4
+ 5
- 6
- Xato
> Avval f(3) = 4, keyin f(4) = 5.
:::
