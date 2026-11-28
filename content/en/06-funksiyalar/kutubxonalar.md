A builder doesn’t make bricks, nails, and hammers — they buy them ready-made. Programmers don’t write every function from scratch either: Python comes with a **standard library** — a collection of thousands of ready-made functions. In this lesson we meet the two most useful ones: **`random`** for random numbers and **`math`** for mathematical calculations.

## Random numbers: the random module

A **module** is a file of ready-made functions. To use it, you first **import** it:

```python
import random              # import the whole module
from random import randint # import just one function
import random as r         # import it under a short name
```

After `import random`, functions are called through the module name: `random.randint(1, 6)`.

| Function | What it does | Example | Result (for example) |
|---|---|---|---|
| `random.randint(a, b)` | Whole number from `a` to `b` (**both included**) | `randint(1, 6)` | `4` |
| `random.random()` | Decimal number from 0 to 1 | `random()` | `0.7316…` |
| `random.uniform(a, b)` | Decimal number from `a` to `b` | `uniform(1, 2)` | `1.42…` |
| `random.choice(list)` | One random item from a list | `choice(["rock", "paper"])` | `"paper"` |
| `random.shuffle(list)` | Shuffles a list (in place) | `shuffle(cards)` | — |
| `random.sample(list, k)` | `k` items with no repeats | `sample(range(1, 50), 6)` | `[7, 31, 2, …]` |

:::note How does a computer create “randomness”?
A computer can’t actually act randomly — it produces a sequence of **pseudo-random** numbers with a clever formula. The sequence depends on a starting number (the **seed**): if you write `random.seed(42)`, you get the same “random” numbers every time. This is very handy when hunting for bugs.
:::

## Mathematical functions: the math module

| Function / constant | What it does | Example | Result |
|---|---|---|---|
| `math.sqrt(x)` | Square root | `sqrt(16)` | `4.0` |
| `math.pow(x, y)` | Power (like `x ** y`) | `pow(2, 10)` | `1024.0` |
| `math.pi` | The number π | `pi` | `3.14159…` |
| `math.ceil(x)` | Rounds up | `ceil(4.1)` | `5` |
| `math.floor(x)` | Rounds down | `floor(4.9)` | `4` |
| `math.gcd(a, b)` | Greatest common divisor (GCD) | `gcd(12, 18)` | `6` |
| `math.factorial(n)` | Factorial `n!` | `factorial(5)` | `120` |
| `math.sin(x)`, `math.cos(x)` | Trigonometry (in radians) | `cos(0)` | `1.0` |
| `math.radians(g)` | Converts degrees to radians | `radians(180)` | `3.14159…` |

There are also **built-in functions** that need no import: `abs()`, `round()`, `min()`, `max()`, `sum()`.

```python-run
import math

r = 5
print("Circle area:", round(math.pi * r ** 2, 2))
print("Hypotenuse (3, 4):", math.sqrt(3 ** 2 + 4 ** 2))
print("Desks for 4 needed for 25 students:", math.ceil(25 / 4))
print("GCD(48, 36) =", math.gcd(48, 36))
print("5! =", math.factorial(5))
```

:::warning Watch your file name
Don’t name your own file `random.py` or `math.py`! Then `import random` loads your file instead of Python’s module, and you get an error saying `randint` can’t be found.
:::

## Real-life example: dice statistics

In a board game you roll two dice. Which total comes up most often: 2, 7, or 12? Let’s check by **experiment**, rolling the dice 1000 times: `random` “rolls” the dice, and `math` helps turn the results into percentages.

## Flowchart

```mermaid
flowchart TD
    A(["Start"]) --> B["import random, counts = {}"]
    B --> C["i = 1"]
    C --> D{"i <= 1000 ?"}
    D -- "Yes" --> E["d1 = randint(1, 6), d2 = randint(1, 6)"]
    E --> F["counts[d1 + d2] += 1"]
    F --> G["i = i + 1"]
    G --> D
    D -- "No" --> H[/"print the percentage of each total"/]
    H --> I[/"the most common total"/]
    I --> Z(["End"])
```

## Code in three languages

:::tabs
```python-run
import random
import math

ROLLS = 1000
counts = {total: 0 for total in range(2, 13)}

for _ in range(ROLLS):
    d1 = random.randint(1, 6)
    d2 = random.randint(1, 6)
    counts[d1 + d2] += 1

for total, n in counts.items():
    percent = n / ROLLS * 100
    print(f"{total:2}: {'█' * math.ceil(percent)} {percent:.1f}%")

most = max(counts, key=counts.get)
print("Most common total:", most)
print("Today's lucky player:", random.choice(["Mia", "Leo", "Zara"]))
```
```scratch
event: when ▶ clicked
variables: set sevens to `0`
control: repeat `1000`
  variables: set d1 to (pick random `1` to `6`)
  variables: set d2 to (pick random `1` to `6`)
  control: if ((d1) + (d2) = `7`) then
    variables: change sevens by `1`
looks: say (join `Sevens: ` sevens)
looks: say (join `Root: ` (sqrt of sevens))
```
```cpp
#include <iostream>
#include <random>
#include <cmath>
using namespace std;

int main() {
    random_device rd;
    mt19937 gen(rd());                          // random number generator
    uniform_int_distribution<int> die(1, 6);    // range 1..6

    int counts[13] = {0};
    for (int i = 0; i < 1000; i++) {
        counts[die(gen) + die(gen)]++;
    }
    for (int s = 2; s <= 12; s++) {
        cout << s << ": " << counts[s] / 10.0 << "%" << endl;
    }
    cout << "sqrt(16) = " << sqrt(16) << ", pi = " << acos(-1.0) << endl;
}
```
:::

:::note Libraries in other languages
In Scratch, a random number comes from the “pick random `1` to `10`” block in **Operators**, while `sqrt`, `abs`, and `sin` live in the “… of …” block. In C++ you add `#include <cmath>` (maths) and `#include <random>` (random numbers) — the equivalent of Python’s `import`.
:::

## Detailed explanation of the code

- `ROLLS = 1000` — a name in capitals marks a **constant**. To change the number of rolls, you edit just one place.
- `{total: 0 for total in range(2, 13)}` — a dictionary comprehension: a key with value `0` for every total from 2 to 12.
- `for _ in range(ROLLS):` — `_` means “we don’t need this variable”; all that matters is repeating 1000 times.
- `random.randint(1, 6)` is a die: both 1 and 6 can come up. (Unlike `range(1, 6)`, the last number **is included**!)
- `math.ceil(percent)` rounds the number of bar blocks up, so even 0.5% shows as one block.
- The result: 7 comes up most often (≈16.7%), because it can be made in 6 ways (1+6, 2+5, 3+4, …), while 2 and 12 can each be made in only one. The numbers change slightly every run — that’s randomness!

## Practice exercises

1. **Password generator.** Using `random.choice`, write `password(length=8)` that builds a password from letters, digits, and symbols. `return` the result and print 3 passwords.
2. **Geometry helper.** Using `math`, write `circumference(r)`, `triangle_area(a, b, c)` (Heron’s formula: `p = (a+b+c)/2`, `S = √(p(p−a)(p−b)(p−c))`), and `distance(x1, y1, x2, y2)`. Test each one with an example.
3. **Duty rota.** Make a list of 10 student names. Shuffle it with `random.shuffle` and assign 2 students to each weekday (5 days). Add `random.seed(1)` and check that the result is the same every time.

:::quiz
? Which values can `random.randint(1, 3)` return?
- Only 1 and 2
+ 1, 2, or 3
- 0, 1, 2, or 3
- Any decimal number
> In `randint(a, b)` both ends are included.
? What is `math.ceil(7.2)`?
- 7
+ 8
- 7.0
- 7.2
> `ceil` always rounds up; use `floor` to round down.
? After `import math`, how do you get a square root?
- `sqrt(25)`
+ `math.sqrt(25)`
- `math.root(25)`
- `25.sqrt()`
> After `import math`, functions are called through the module name: `math.sqrt()`.
:::
