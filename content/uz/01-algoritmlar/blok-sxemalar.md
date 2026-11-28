Algoritmni sōz bilan yoziş mumkin, lekin uzun algoritmlarda çalkaşib ketiş oson. Şuning uçun dasturçilar algoritmni **rasm** kōrinişida ham tasvirlaydi. Bunday rasm **blok-sxema** deb ataladi.

## Blok-sxema elementlari

Blok-sxemada har bir şakl ōz ma’nosiga ega, şakllar esa strelkalar bilan boḡlanadi. Strelka keyingi qadam qaysi ekanini kōrsatadi.

| Şakl | Nomi | Ma’nosi |
|---|---|---|
| ⬭ Oval | Boşlaş / Tugaş | Algoritmning boşi va oxiri |
| ▱ Parallelogramm | Kiritiş / Çiqariş | Ma’lumot oliş yoki ekranga çiqariş |
| ▭ Tōrtburçak | Jarayon | Hisoblaş, qiymat beriş |
| ◇ Romb | Şart (tekşiriş) | Ha / Yōq javobli savol |

## Algoritm turlari

Barça algoritmlar uçta asosiy tuzilmadan quriladi.

### Çiziqli algoritm

Qadamlar birin-ketin, heç qanday tanlovsiz bajariladi. Masalan, tōrtburçak yuzini hisoblaş: *a ni kirit → b ni kirit → S = a × b → S ni çiqar*.

### Tarmoqlanuvçi algoritm

Şartga qarab ikki yōldan biri tanlanadi. Masalan, “Yomḡir yoḡyaptimi? **Ha** — soyabon ol. **Yōq** — soyabonsiz çiq.” Blok-sxemada bu romb bilan tasvirlanadi.

Quyidagi animatsiyada son juft yoki toq ekanini aniqlovçi algoritm işlaydi. Turli sonlarni kiritib, yōl qanday ōzgarişini kuzating.

::: widget flowchart

:::note % belgisi nima?
`n % 2` — **n ni 2 ga bōlgandagi qoldiq**. Juft sonlarda qoldiq 0, toq sonlarda 1 bōladi. Masalan, `7 % 2 = 1`, `10 % 2 = 0`.
:::

### Takrorlanuvçi algoritm (sikl)

Ba’zi qadamlar şart bajarilgunça qayta-qayta bajariladi. Masalan, “Paqir tōlmagan bōlsa — yana bir krujka suv quy”. Blok-sxemada strelka orqaga qaytadi va halqa hosil qiladi. Sikllarni 4-bobda batafsil ōrganamiz.

## Blok-sxemadan kodga

Yuqoridagi juft-toq blok-sxemasi turli tillarda quyidagiça yoziladi. Python versiyasida `n` ning qiymatini ōzgartirib, işga tuşirib kōring.

:::tabs
```python-run
n = 7
if n % 2 == 0:
    print("Juft son")
else:
    print("Toq son")
```
```scratch
event: ▶ bosilganda
variables: n ni `7` ga tenglaş
control: agar n mod 2 = 0 bōlsa
  looks: `Juft son` de
control: aks holda
  looks: `Toq son` de
```
```cpp
#include <iostream>
int main() {
    int n = 7;
    if (n % 2 == 0) std::cout << "Juft son";
    else std::cout << "Toq son";
}
```
```javascript
let n = 7;
if (n % 2 === 0) console.log("Juft son");
else console.log("Toq son");
```
:::

Romb (şart) Python’da `if` va `else` sōzlariga aylandi. Içkariga surilgan (4 bōş joy) qatorlar şu şoxçaga tegişli ekanini bildiradi. Bu haqda 3-bobda gaplaşamiz.

## Maşqlar

1. Kvadrat perimetrini hisoblovçi çiziqli algoritm blok-sxemasini daftaringizga çizing.
2. “Svetofor” algoritmini tarmoqlanuvçi blok-sxema kōrinişida çizing: qizil — tōxta, yaşil — yur.
3. Animatsiyada `0` va `-3` sonlarini sinab kōring. Natija tōḡrimi?
4. Python kodini şunday ōzgartiringki, son 3 ga bōlinsa “3 ga karrali” deb çiqarsin.

:::quiz
? Blok-sxemada şart qaysi şakl bilan tasvirlanadi?
- Oval
- Tōrtburçak
+ Romb
- Parallelogramm
> Romb içidagi savolga “Ha” yoki “Yōq” deb javob beriladi.
? Qaysi algoritmda qadamlar heç qanday tanlovsiz ketma-ket bajariladi?
+ Çiziqli
- Tarmoqlanuvçi
- Takrorlanuvçi
? `9 % 2` nimaga teng?
- 4
- 4.5
+ 1
- 0
> 9 ni 2 ga bōlsak, 4 marta siḡadi va 1 qoladi.
:::
