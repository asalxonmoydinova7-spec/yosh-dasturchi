Agar siz Scratch’dan Python’ga ōtayotgan bōlsangiz, bu jadval eng yaqin yordamçingiz bōladi. Har bir Scratch blokining Python, C++ va JavaScript’dagi muqobili kōrsatilgan.

## Asosiy taqqoslaş

| Vazifa | Scratch | Python | C++ | JavaScript |
|---|---|---|---|---|
| Ekranga çiqariş | `Salom de` | `print("Salom")` | `cout << "Salom";` | `console.log("Salom")` |
| Ma’lumot sōraş | `… deb sōra va kut` | `x = input("…")` | `cin >> x;` | `x = prompt("…")` |
| Ōzgaruvçi beriş | `x ni 5 ga tenglaş` | `x = 5` | `int x = 5;` | `let x = 5;` |
| Ōzgaruvçini ōzgartiriş | `x ni 1 ga ōzgartiriş` | `x += 1` | `x++;` | `x++;` |
| Şart | `agar … bōlsa` | `if …:` | `if (…) { }` | `if (…) { }` |
| Aks holda | `aks holda` | `else:` | `else { }` | `else { }` |
| N marta takrorlaş | `10 marta takrorlaş` | `for i in range(10):` | `for (int i=0; i<10; i++)` | `for (let i=0; i<10; i++)` |
| Şartgaça takrorlaş | `… bōlgunça takrorlaş` | `while not …:` | `while (!…)` | `while (!…)` |
| Abadiy takrorlaş | `doimo` | `while True:` | `while (true)` | `while (true)` |
| Tasodifiy son | `1 dan 10 gaça tasodifiy` | `random.randint(1, 10)` | `rand() % 10 + 1` | `Math.floor(Math.random()*10)+1` |
| Rōyxatga qōşiş | `… ni rōyxatga qōşiş` | `r.append(…)` | `v.push_back(…);` | `r.push(…)` |
| Rōyxat uzunligi | `rōyxat uzunligi` | `len(r)` | `v.size()` | `r.length` |
| Mening blokim | `… ni aniqlaş` | `def nom():` | `void nom() { }` | `function nom() { }` |
| Va / yoki / emas | `va`, `yoki`, `emas` | `and`, `or`, `not` | `&&`, `\|\|`, `!` | `&&`, `\|\|`, `!` |

## Bitta dastur — tōrt tilda

Quyidagi dastur 1 dan 10 gaça sonlarni kōrib çiqadi va juftlarini çiqaradi. Tablarni almaştirib, tillarni taqqoslang — tanlangan til sahifadagi barça misollarda saqlanadi.

:::tabs
```scratch
event: ▶ bosilganda
variables: son ni `1` ga tenglaş
control: `10` marta takrorlaş
  control: agar son mod 2 = 0 bōlsa
    looks: son de `0.5` soniya
  variables: son ni `1` ga ōzgartiriş
```
```python-run
for son in range(1, 11):
    if son % 2 == 0:
        print(son)
```
```cpp
#include <iostream>
int main() {
    for (int son = 1; son <= 10; son++) {
        if (son % 2 == 0) {
            std::cout << son << "\n";
        }
    }
}
```
```javascript
for (let son = 1; son <= 10; son++) {
  if (son % 2 === 0) {
    console.log(son);
  }
}
```
:::

## Asosiy farqlar

| Xususiyat | Scratch | Python | C++ | JavaScript |
|---|---|---|---|---|
| Yoziş usuli | Bloklarni sudraş | Matn | Matn | Matn |
| Bloklar çegarasi | Blok şakli | Çekiniş (4 bōş joy) | `{ }` | `{ }` |
| Qator oxiri | — | Heç narsa | `;` majburiy | `;` ixtiyoriy |
| Ōzgaruvçi turi | Avtomatik | Avtomatik | Yoziş şart (`int`, `double`) | Avtomatik |
| Rōyxat indeksi | 1 dan | 0 dan | 0 dan | 0 dan |
| Qayerda işlaydi | Brauzer | Hamma joyda | Kompilyatsiyadan keyin | Brauzer va server |

:::note Qaysi tilni keyin ōrganiş kerak?
Python’ni yaxşi ōzlaştirgaç, maqsadingizga qarab tanlang: veb-saytlar uçun — **JavaScript**, olimpiada masalalari va tezkor dasturlar uçun — **C++**, sun’iy intellekt va ma’lumotlar tahlili uçun — Python’ni çuqurroq ōrganişda davom eting.
:::
