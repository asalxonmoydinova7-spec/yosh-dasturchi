Uşbu bōlimda qōllanmada uçraydigan asosiy atamalar alifbo tartibida berilgan. Biror sōzni tez topiş uçun yuqoridagi qidiruvdan foydalaning (klaviaturada `/` tugmasi).

## A–I

| Atama | Inglizça | Ma’nosi |
|---|---|---|
| Algoritm | algorithm | Natijaga olib keluvçi aniq qadamlar ketma-ketligi |
| Argument | argument | Funksiya çaqirilganda unga beriladigan qiymat |
| Blok-sxema | flowchart | Algoritmning şakllar va strelkalar bilan tasviri |
| Butun son | integer (`int`) | Kasr qismi yōq son: `5`, `-12` |
| Çekiniş | indentation | Qator boşidagi bōş joylar; Python’da bloklarni belgilaydi |
| Çeksiz sikl | infinite loop | Şarti heç qaçon False bōlmaydigan sikl |
| Dastur | program | Dasturlaş tilida yozilgan algoritm |
| Funksiya | function | Nom berilgan, qayta çaqiriladigan kod bōlagi |
| Haqiqiy son | float | Kasr qismli son: `3.14` |
| Indeks | index | Rōyxat elementining tartib raqami (0 dan boşlanadi) |
| Izoh | comment | `#` dan keyingi, Python bajarmaydigan matn |

## K–R

| Atama | Inglizça | Ma’nosi |
|---|---|---|
| Kiritiş | input | Foydalanuvçidan ma’lumot oliş |
| Konkatenatsiya | concatenation | Matnlarni `+` bilan ulaş |
| Mantiqiy qiymat | boolean (`bool`) | `True` yoki `False` |
| Metod | method | Obyektga tegişli funksiya: `royxat.append()` |
| Modul | module | Tayyor funksiyalar tōplami: `random`, `turtle` |
| Operator | operator | Amal belgisi: `+`, `==`, `and` |
| Parametr | parameter | Funksiya ta’rifidagi qavs içidagi nom |
| Qiymat beriş | assignment | `=` yordamida ōzgaruvçiga qiymat yoziş |
| Rōyxat | list | Tartiblangan qiymatlar tōplami: `[1, 2, 3]` |

## S–Y

| Atama | Inglizça | Ma’nosi |
|---|---|---|
| Satr (matn) | string (`str`) | Qōştirnoq içidagi belgilar ketma-ketligi |
| Şart | condition | True yoki False bōladigan ifoda |
| Sikl | loop | Kod qismini takroriy bajariş |
| Sintaksis | syntax | Tilning yoziliş qoidalari |
| Xato (bag) | bug | Dasturdagi notōḡri işlaşga sabab bōlgan joy |
| Xatoni tuzatiş | debugging | Xatoni topiş va bartaraf etiş jarayoni |
| Ōzgaruvçi | variable | Xotiradagi nomlangan quti |

## Python’ning kalit sōzlari

Bu sōzlar Python uçun maxsus ma’noga ega, ularni ōzgaruvçi nomi sifatida işlatib bōlmaydi.

| Sōz | Vazifasi | Bob |
|---|---|---|
| `if`, `elif`, `else` | Şart | 3 |
| `and`, `or`, `not` | Mantiqiy amallar | 3 |
| `True`, `False`, `None` | Maxsus qiymatlar | 2, 6 |
| `for`, `in`, `while` | Sikllar | 4 |
| `break`, `continue` | Siklni boşqariş | 4 |
| `def`, `return` | Funksiyalar | 6 |
| `import` | Modulni ulaş | 7, 8 |

## Kōp uçraydigan xatolar

| Xato | Sababi | Qanday tuzatiladi |
|---|---|---|
| `SyntaxError` | Yoziliş qoidasi buzilgan | Qavs, qōştirnoq, `:` ni tekşiring |
| `IndentationError` | Çekiniş notōḡri | Blok içidagi qatorlarni 4 bōş joy bilan suring |
| `NameError` | Nom topilmadi | Ōzgaruvçi yaratilganmi, nomi tōḡrimi? |
| `TypeError` | Mos kelmaydigan turlar | `str()`, `int()` bilan turni ōzgartiring |
| `ValueError` | Notōḡri qiymat | Masalan, `int("salom")` — raqam kiriting |
| `IndexError` | Indeks çegaradan taşqarida | Indeks 0 … len-1 oraliḡida bōlişi kerak |
| `ZeroDivisionError` | Nolga bōliş | Bōluvçi 0 emasligini oldin tekşiring |

:::tip Xatolarni ōyin orqali ōrganing
**“Xato ovçisi”** ōyinida uşbu xatolarning har biri bilan amalda tanişasiz.
:::
