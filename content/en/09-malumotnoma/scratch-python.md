If you are moving from Scratch to Python, this table will be your best helper. Each Scratch block is shown next to its Python, C++, and JavaScript equivalent.

## Main comparison

| Task | Scratch | Python | C++ | JavaScript |
|---|---|---|---|---|
| Show output | `say Hello` | `print("Hello")` | `cout << "Hello";` | `console.log("Hello")` |
| Ask for data | `ask … and wait` | `x = input("…")` | `cin >> x;` | `x = prompt("…")` |
| Set a variable | `set x to 5` | `x = 5` | `int x = 5;` | `let x = 5;` |
| Change a variable | `change x by 1` | `x += 1` | `x++;` | `x++;` |
| Condition | `if … then` | `if …:` | `if (…) { }` | `if (…) { }` |
| Otherwise | `else` | `else:` | `else { }` | `else { }` |
| Repeat N times | `repeat 10` | `for i in range(10):` | `for (int i=0; i<10; i++)` | `for (let i=0; i<10; i++)` |
| Repeat until | `repeat until …` | `while not …:` | `while (!…)` | `while (!…)` |
| Forever | `forever` | `while True:` | `while (true)` | `while (true)` |
| Random number | `pick random 1 to 10` | `random.randint(1, 10)` | `rand() % 10 + 1` | `Math.floor(Math.random()*10)+1` |
| Add to a list | `add … to list` | `r.append(…)` | `v.push_back(…);` | `r.push(…)` |
| List length | `length of list` | `len(r)` | `v.size()` | `r.length` |
| My Block | `define …` | `def name():` | `void name() { }` | `function name() { }` |
| And / or / not | `and`, `or`, `not` | `and`, `or`, `not` | `&&`, `\|\|`, `!` | `&&`, `\|\|`, `!` |

## One program — four languages

This program goes through the numbers 1 to 10 and prints the even ones. Switch the tabs and compare — your chosen language is remembered for every example on the page.

:::tabs
```scratch
event: when ▶ clicked
variables: set n to `1`
control: repeat `10`
  control: if n mod 2 = 0 then
    looks: say n for `0.5` seconds
  variables: change n by `1`
```
```python-run
for n in range(1, 11):
    if n % 2 == 0:
        print(n)
```
```cpp
#include <iostream>
int main() {
    for (int n = 1; n <= 10; n++) {
        if (n % 2 == 0) {
            std::cout << n << "\n";
        }
    }
}
```
```javascript
for (let n = 1; n <= 10; n++) {
  if (n % 2 === 0) {
    console.log(n);
  }
}
```
:::

## Key differences

| Feature | Scratch | Python | C++ | JavaScript |
|---|---|---|---|---|
| How you write | Dragging blocks | Text | Text | Text |
| Block boundaries | Block shape | Indentation (4 spaces) | `{ }` | `{ }` |
| End of a line | — | Nothing | `;` required | `;` optional |
| Variable type | Automatic | Automatic | Must be written (`int`, `double`) | Automatic |
| List index | From 1 | From 0 | From 0 | From 0 |
| Where it runs | Browser | Everywhere | After compiling | Browser and server |

:::note Which language next?
Once you know Python well, choose by goal: **JavaScript** for websites, **C++** for olympiads and fast programs, or go deeper into Python for AI and data science.
:::
