At a cinema box office, the ticket price depends on several things at once: how old the viewer is, whether it is the weekend, and whether they have a student card. One `if` is not enough here: conditions need to be **combined**, **nested** inside each other, or **chosen** from many options in order. That is what this lesson is about.

## Theory: combining conditions

In the previous lesson we met `and`, `or`, and `not`. Now we use them in complex expressions.

| Operator | Meaning | When is it `True`? | Example |
|---|---|---|---|
| `A and B` | and | both are `True` | `age >= 7 and age <= 18` |
| `A or B` | or | at least one is `True` | `day == "saturday" or day == "sunday"` |
| `not A` | not | when `A` is `False` | `not rain` |

### Order of evaluation

Python first evaluates comparisons (`<`, `==`, …), then `not`, then `and`, and `or` last. When in doubt — **use parentheses**: `(a or b) and c` and `a or (b and c)` give different results.

:::tip Short form
In Python you can write a range just like in maths: `7 <= age <= 18` is the same as `age >= 7 and age <= 18`.
:::

### Nested conditions

You can write another `if` inside an `if`. The inner condition is checked **only when the outer one is true**. Indentation (4 spaces) shows which block each `if` belongs to.

### Short-circuit evaluation

With `and`, if the first part is `False`, the second part is not checked at all; with `or`, if the first part is `True`. This protects you from errors: in `b != 0 and a / b > 2`, the division never happens when `b` is zero.

### `match-case` — choosing from many options

When one variable is compared with many values, you can use `match` instead of a long `elif` chain (Python 3.10+):

```python
match day:
    case "saturday" | "sunday":
        print("Weekend")
    case "friday":
        print("Short day")
    case _:
        print("Weekday")
```

`|` means “or”, and `_` means “any other case” (like `else`).

## Real-life example: a cinema ticket price

The cinema’s rules:

- children aged 6 and under — **free**;
- ages 7–18 — **$8**, or **$5** with a student card;
- adults — **$12**, or **$14** at the weekend.

## Flowchart

```mermaid
flowchart TD
    A(["Start"]) --> B[/"age, day, student_card"/]
    B --> C{"age <= 6 ?"}
    C -- "Yes" --> D["price = 0"]
    C -- "No" --> E{"7 <= age <= 18 ?"}
    E -- "Yes" --> F{"has a student card?"}
    F -- "Yes" --> G["price = 5"]
    F -- "No" --> H["price = 8"]
    E -- "No" --> I{"saturday or sunday?"}
    I -- "Yes" --> J["price = 14"]
    I -- "No" --> K["price = 12"]
    D --> L[/"print price"/]
    G --> L
    H --> L
    J --> L
    K --> L
    L --> Z(["End"])
```

## Code in three languages

:::tabs
```python-run
age = 14
day = "saturday"
student_card = True

if age <= 6:
    price = 0
elif 7 <= age <= 18:
    if student_card:
        price = 5
    else:
        price = 8
else:
    if day == "saturday" or day == "sunday":
        price = 14
    else:
        price = 12

print("Ticket price: $", price, sep="")

match day:
    case "saturday" | "sunday":
        print("It's the weekend — the cinema will be full!")
    case _:
        print("It's a weekday — plenty of free seats.")
```
```scratch
event: when ▶ clicked
sensing: ask `How old are you?` and wait
variables: set age to (answer)
control: if (age) < `7` then
  variables: set price to `0`
control: else
  control: if ((age) < `19`) then
    control: if (student_card = `yes`) then
      variables: set price to `5`
    control: else
      variables: set price to `8`
  control: else
    control: if ((day = `saturday`) or (day = `sunday`)) then
      variables: set price to `14`
    control: else
      variables: set price to `12`
looks: say (join `Price: $` price)
```
```cpp
#include <iostream>
#include <string>
using namespace std;

int main() {
    int age = 14;
    string day = "saturday";
    bool studentCard = true;
    int price;

    if (age <= 6) {
        price = 0;
    } else if (age >= 7 && age <= 18) {
        price = studentCard ? 5 : 8;
    } else if (day == "saturday" || day == "sunday") {
        price = 14;
    } else {
        price = 12;
    }
    cout << "Ticket price: $" << price << endl;
}
```
:::

:::note Differences between languages
Python’s `and`, `or`, `not` are written `&&`, `||`, `!` in C++. In Scratch they are the `and`, `or`, `not` blocks in the green **Operators** category. C++’s `condition ? a : b` is the equivalent of Python’s `a if condition else b`.
:::

## Detailed explanation of the code

- `if age <= 6` — the first check. If it is true, the `elif` and `else` parts are **not looked at at all**.
- `elif 7 <= age <= 18` — a chained comparison. We only get here when `age > 6`, so the `7 <=` part could be left out — but writing it explicitly makes the code easier to read.
- The inner `if student_card:` — `student_card` already holds `True`/`False`, so there is no need to compare it with `== True`.
- `day == "saturday" or day == "sunday"` — both sides must be full comparisons. Writing `day == "saturday" or "sunday"` is a **bug**: the second part is always `True`!
- `match day:` — the value of `day` is compared with each `case` in turn. The first match runs, and the `match` ends.

:::warning A common mistake
`if x == 1 or 2:` does **not** mean “x equals 1 or 2”. Python reads it as `(x == 1) or 2`, and since `2` is always truthy, the condition is always met. The right way: `if x == 1 or x == 2:` or `if x in (1, 2):`.
:::

## Practice exercises

1. **Leap year.** A year is a leap year if it is divisible by 4 and not by 100, **or** if it is divisible by 400. Decide with one complex condition whether an entered year is a leap year (`2024` → yes, `1900` → no, `2000` → yes).
2. **Type of triangle.** Three side lengths are entered. First check that the triangle exists (any two sides add up to more than the third), then use nested conditions to decide whether it is equilateral, isosceles, or scalene.
3. **A `match` calculator.** Two numbers and an operator (`+`, `-`, `*`, `/`) are entered. Use `match` to compute the result; for `/` with a zero divisor, print “You can’t divide by zero”; use `case _` for an unknown operator.

:::quiz
? If `x = 5`, what is `x > 3 and x < 10`?
+ `True`
- `False`
- `5`
- An error
> Both conditions hold: 5 > 3 and 5 < 10, so the result of `and` is `True`.
? What is the value of `not (3 > 1 or 2 > 5)`?
- `True`
+ `False`
- `None`
- An error
> Inside the parentheses, `3 > 1 or 2 > 5` is `True`, and `not True` is `False`.
? What does `case _:` mean inside a `match`?
- An empty string
- The underscore character
+ Every other case (like `else`)
- An error
> `_` is the “any value” pattern. This block runs when none of the previous `case`s matched.
:::
