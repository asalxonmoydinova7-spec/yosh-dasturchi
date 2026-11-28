Picture an electric kettle with a temperature dial: 80° for green tea, 100° for black tea. It is one kettle, but depending on the **input** it works differently each time. Functions work the same way: we give them data through **parameters**, and a single function fits many situations. In the previous lesson we met parameters briefly; now we study them in depth.

## Input data: parameters and arguments

A **parameter** is a **variable name** written in the parentheses of a function definition (the `def` line). An **argument** is the **actual value** given to that parameter when the function is called.

```python
def greet(name):          # name — a parameter
    print(f"Hi, {name}!")

greet("Mia")              # "Mia" — an argument
greet("Leo")              # "Leo" — an argument
```

| Term | Where it is written | Example | Comparison |
|---|---|---|---|
| **Parameter** | In the `def` line | `name` | An empty box on a form: “Name: ____” |
| **Argument** | In the call | `"Mia"` | The actual answer written in the box |

When the function is called, Python **copies** the argument’s value into the parameter — `name = "Mia"` — and runs the function body. When the function ends, the `name` variable disappears: it lives only inside the function (a **local variable**).

:::warning The number of arguments must match
`greet()` (no argument) or `greet("Mia", "Leo")` (an extra argument) raises a **TypeError**. Python expects exactly one value for each parameter (unless it has a default value).
:::

## Default values

Sometimes a parameter almost always gets the same value. Then we give it a **default value**: if no argument is passed in the call, the default is used.

```python-run
def brew_tea(kind, temperature=100):
    print(f"{kind} tea is brewing at {temperature}° ☕")

brew_tea("Black")                  # temperature = 100 (default)
brew_tea("Green", 80)              # temperature = 80
brew_tea("White", temperature=75)  # keyword argument
```

Rules:

1. Parameters with default values must come **last**: `def f(a, b=1)` is correct, `def f(a=1, b)` is a `SyntaxError`.
2. A default value is evaluated **once, when the function is created**. So don’t use a list (`[]`) as a default — use `None` instead.

You have already used parameters with default values in `print()`: in `print("a", "b", sep="-", end="!")`, `sep=" "` and `end="\n"` are the defaults.

## Functions with several parameters

A function can have as many parameters as you like. Arguments can be passed in two ways:

| Way | How it works | Example |
|---|---|---|
| **Positional** | Matched by order | `rectangle(5, 3)` → `a=5, b=3` |
| **Keyword** | Matched by name, order doesn’t matter | `rectangle(b=3, a=5)` |

```python-run
def profile(name, age, city="London", grade=None):
    text = f"{name}, {age} years old, {city}"
    if grade is not None:
        text += f", year {grade}"
    print(text)

profile("Mia", 12)                          # positional + defaults
profile("Leo", 11, "Leeds", 5)              # all positional
profile(age=13, name="Zara", grade=7)       # keyword — any order
```

:::tip Keyword arguments make code readable
`open_account(100, True, False)` is hard to read. `open_account(amount=100, sms=True, email=False)` explains itself. When there are many parameters, use keyword arguments. Positional arguments always come **before** keyword ones.
:::

## Real-life example: a shop discount

An online shop calculates the final price of each product. The inputs are the **price**, the **quantity** (usually 1), and the **discount percentage** (usually 0%). One `final_price` function handles every case: a normal purchase, several items, and a sale.

## Flowchart

```mermaid
flowchart TD
    A(["final_price(price, qty=1, discount=0)"]) --> B["total = price * qty"]
    B --> C{"0 <= discount <= 100 ?"}
    C -- "No" --> D[/"Error: invalid discount"/]
    C -- "Yes" --> E["total = total - total * discount / 100"]
    E --> F[/"print total"/]
    D --> Z(["End"])
    F --> Z
```

## Code in three languages

:::tabs
```python-run
def final_price(price, qty=1, discount=0):
    if not 0 <= discount <= 100:
        print("Error: the discount must be between 0 and 100")
        return
    total = price * qty
    total = total - total * discount / 100
    print(f"{qty} × ${price}, {discount}% off → ${total:,.2f}")

final_price(12)                      # 1 item, no discount
final_price(12, 3)                   # 3 items
final_price(12, 3, 20)               # 3 items, 20% sale
final_price(price=50, discount=10)   # keyword arguments
final_price(10, discount=150)        # invalid discount
```
```scratch
myblocks: define final price (price) (qty) (discount)
  variables: set total to ((price) * (qty))
  variables: set total to (total - ((total * (discount)) / `100`))
  looks: say (join `Price: ` total) for `2` seconds
event: when ▶ clicked
myblocks: final price `12` `1` `0`
myblocks: final price `12` `3` `20`
```
```cpp
#include <iostream>
using namespace std;

// In C++ default values also go on the last parameters
void finalPrice(double price, int qty = 1, double discount = 0) {
    if (discount < 0 || discount > 100) {
        cout << "Error: invalid discount" << endl;
        return;
    }
    double total = price * qty;
    total -= total * discount / 100;
    cout << qty << " items, " << discount << "% off -> " << total << endl;
}

int main() {
    finalPrice(12);
    finalPrice(12, 3);
    finalPrice(12, 3, 20);
}
```
:::

:::note Parameters in Scratch
In Scratch, under “My Blocks” → “Make a Block”, you add **inputs** (number or text) — these are the parameters. Scratch has no default values or keyword arguments: you must fill in every input each time.
:::

## Detailed explanation of the code

- `def final_price(price, qty=1, discount=0):` — one required parameter (`price`) and two with defaults. The required one comes first — that’s the rule.
- `if not 0 <= discount <= 100:` — **input validation**. A good function doesn’t blindly trust a wrong argument.
- `return` (with no value) stops the function right there; the following lines don’t run.
- `total * discount / 100` works out the percentage: 20% of 36 = 7.20.
- `{total:,.2f}` prints the number with a thousands separator and 2 decimal places: `28.80`.
- `final_price(price=50, discount=10)` — `qty` is skipped and gets its default `1`. Keyword arguments let you “jump over” a middle parameter.

## Practice exercises

1. **Greeting.** Write `hello(name, lang="en")`: with `lang="en"` it prints “Hello”, with `"uz"` — “Salom”, with `"ru"` — “Привет”, followed by the name. Call it 3 times with positional and keyword arguments.
2. **Rectangle drawer.** `rectangle(width, height, symbol="*")` draws a rectangle of the given size out of symbols (for example 5 × 3). Try it with `symbol="#"` too.
3. **BMI calculator.** `bmi(weight, height, unit="m")` prints the body mass index (`weight / height²`). With `unit="cm"`, convert the height to metres first. Print an error message for invalid values (negative or zero).

:::quiz
? Given `def f(a, b=5):`, what is `b` when `f(2)` is called?
- 2
+ 5
- `None`
- An error
> No argument was passed for `b`, so the default value `5` is used.
? Which definition is **wrong**?
- `def f(a, b=1):`
- `def f(a=1, b=2):`
+ `def f(a=1, b):`
- `def f(a, b):`
> Parameters with defaults must come after the parameters without them.
? How does `profile(age=12, name="Mia")` work for `def profile(name, age):`?
+ Correctly: `name="Mia"`, `age=12`
- Error: wrong order
- `name=12`, `age="Mia"`
- Only `age` is passed
> Keyword arguments are matched by name, so their order doesn’t matter.
:::
