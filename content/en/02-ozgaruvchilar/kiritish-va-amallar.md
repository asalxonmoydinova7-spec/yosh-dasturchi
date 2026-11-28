So far our programs printed the same result every time. A real program **talks to the user**: it asks a question, reads the answer, and acts on it. For that we use the `input()` function.

## input() — reading data from the user

```python-run
name = input("What is your name? ")
print("Hello,", name + "!")
```

Press “▶ Run” — the browser opens a box asking for your name.

:::warning input() always returns text
Even if the user types `15`, `input()` returns the text `"15"`. To calculate with it, convert it with `int()` or `float()`.
:::

```python-run
age = int(input("How old are you? "))
print("Next year you will be", age + 1)
```

## Arithmetic

Python is a great calculator. Change a and b in the lab below and watch every result.

::: widget operator-explorer

| Operation | Sign | Example | Result |
|---|---|---|---|
| Addition | `+` | `7 + 3` | `10` |
| Subtraction | `-` | `7 - 3` | `4` |
| Multiplication | `*` | `7 * 3` | `21` |
| Division | `/` | `7 / 2` | `3.5` |
| Floor division | `//` | `7 // 2` | `3` |
| Remainder | `%` | `7 % 2` | `1` |
| Power | `**` | `2 ** 3` | `8` |

### Order of operations

Python follows the maths order: brackets, then powers, then multiplication and division, then addition and subtraction.

```python-run
print(2 + 3 * 4)      # 14, because 3 * 4 comes first
print((2 + 3) * 4)    # 20, because the brackets come first
print(2 ** 3 ** 2)    # 512 — powers go right to left
```

## // and % — a useful pair

Together they answer “how many fit completely, and how much is left?”

```python-run
sweets = 23
kids = 5
print("Each gets:", sweets // kids)
print("Left over:", sweets % kids)
```

:::tip Hours and minutes
How many hours is 200 minutes? `200 // 60 = 3` hours and `200 % 60 = 20` minutes. This trick is used a lot for time, money, and units.
:::

## Mini project: a rectangle calculator

:::tabs
```python-run
a = float(input("Length: "))
b = float(input("Width: "))
print("Area:", a * b)
print("Perimeter:", 2 * (a + b))
```
```scratch
event: when ▶ clicked
sensing: ask `Length?` and wait
variables: set a to answer
sensing: ask `Width?` and wait
variables: set b to answer
looks: say a * b
```
```cpp
#include <iostream>
int main() {
    double a, b;
    std::cout << "Length: "; std::cin >> a;
    std::cout << "Width: ";  std::cin >> b;
    std::cout << "Area: " << a * b << "\n";
    std::cout << "Perimeter: " << 2 * (a + b);
}
```
```javascript
const a = Number(prompt("Length:"));
const b = Number(prompt("Width:"));
console.log("Area:", a * b);
console.log("Perimeter:", 2 * (a + b));
```
:::

## Exercises

1. Ask for two numbers and print their sum, difference, and product.
2. The user types their birth year — the program calculates their age.
3. Read a number of seconds and print it as “X minutes Y seconds”.
4. Ask for a circle’s radius and calculate its area (`3.14 * r ** 2`).

:::quiz
? What is `17 // 5`?
- 3.4
+ 3
- 2
- 4
> Floor division: 5 fits into 17 three whole times.
? What is `17 % 5`?
- 3
+ 2
- 0
- 3.4
> 17 = 5 * 3 + 2, so the remainder is 2.
? What type does `input()` return?
- int
- float
+ str
- It depends on what is typed
> Always text — convert it with int() or float().
:::
