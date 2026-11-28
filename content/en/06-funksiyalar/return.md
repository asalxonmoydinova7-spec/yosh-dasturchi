Work out `25 × 4` on a calculator and `100` appears on the screen — and you can use that result in the next step: `+ 50 =`. If the calculator only **showed** the result and then wiped it, it would be very hard to use. Functions are the same: `print` only shows a result, while `return` **gives it back** — then you can store it, use it in another calculation, or pass it to another function.

## The difference between print and return

These two commands are often confused, because in both cases something “appears”. In fact, they do completely different jobs:

| | `print(x)` | `return x` |
|---|---|---|
| What it does | **Shows** `x` on the screen | **Gives** `x` back to where the function was called |
| Who it is for | The user (a person) | The program (code) |
| Does it stop the function? | No, the next lines run | **Yes**, the function ends immediately |
| Can the result be used? | No — it’s just text | Yes — store it in a variable, calculate with it |
| The function returns | `None` (if there is no `return`) | `x` |

```python-run
def square_print(n):
    print(n * n)

def square_return(n):
    return n * n

a = square_print(4)     # 16 appears on screen, but...
b = square_return(4)    # nothing appears on screen
print("a =", a)         # a = None
print("b =", b)         # b = 16
print("b + 1 =", b + 1) # we can calculate with the result
```

:::warning Code after return doesn’t run
```python
def f():
    return 1
    print("This is never printed")
```
`return` ends the function **immediately**. You can put it inside a condition to “exit early” from a function.
:::

### Several returns

A function can have several `return`s — whichever is reached first is the one that runs:

```python-run
def sign(n):
    if n > 0:
        return "positive"
    if n < 0:
        return "negative"
    return "zero"

print(sign(5), sign(-3), sign(0))
```

## Storing the result in a variable

A returned value can be used like any ordinary value:

1. **Store it in a variable:** `area = rectangle(5, 3)`
2. **Use it in an expression:** `total = price(2) + price(5)`
3. **Use it in a condition:** `if is_even(n):`
4. **Pass it to another function:** `print(square(square(2)))` — evaluated from the inside out.

### Returning several values

In Python you can return several values separated by commas — they come back as a **tuple** and can be unpacked straight into several variables:

```python-run
def min_max(numbers):
    return min(numbers), max(numbers)

low, high = min_max([7, 2, 9, 4])
print("Smallest:", low, "| Largest:", high)
```

:::tip A good function is a “pure” function
Let calculating functions `return` their result and let the calling code decide how to show it. Then the same function can be reused to print to the screen, write to a file, or feed another calculation.
:::

## Real-life example: an end-of-term mark

A teacher works out each student’s **average mark** and then turns it into an **end-of-term mark**: 4.5 and above — “5”, 3.5 and above — “4”, from 2.5 — “3”, otherwise “2”. Two functions are needed: `average()` returns a number, and `term_mark()` takes that number and returns a mark. They are linked into a “chain” through `return`.

## Flowchart

```mermaid
flowchart TD
    A(["Start"]) --> B["marks = [5, 4, 5, 3, 5]"]
    B --> C["avg = average(marks)"]
    C --> D["term_mark(avg)"]
    D --> E{"avg >= 4.5 ?"}
    E -- "Yes" --> F["return 5"]
    E -- "No" --> G{"avg >= 3.5 ?"}
    G -- "Yes" --> H["return 4"]
    G -- "No" --> I{"avg >= 2.5 ?"}
    I -- "Yes" --> J["return 3"]
    I -- "No" --> K["return 2"]
    F --> L[/"print the mark"/]
    H --> L
    J --> L
    K --> L
    L --> Z(["End"])
```

## Code in three languages

:::tabs
```python-run
def average(marks):
    return sum(marks) / len(marks)

def term_mark(score):
    if score >= 4.5:
        return 5
    if score >= 3.5:
        return 4
    if score >= 2.5:
        return 3
    return 2

register = {
    "Mia": [5, 4, 5, 3, 5],
    "Leo": [5, 5, 5, 4, 5],
    "Zara": [3, 4, 3, 3, 2],
}
for name, marks in register.items():
    avg = average(marks)            # the result is stored in a variable
    mark = term_mark(avg)           # and passed to another function
    print(f"{name:5} average {avg:.1f} → term mark: {mark}")

class_avg = average([term_mark(average(m)) for m in register.values()])
print("Class average term mark:", round(class_avg, 2))
```
```scratch
myblocks: define term mark (score)
  control: if ((score) > `4.4`) then
    variables: set result to `5`
  control: else
    control: if ((score) > `3.4`) then
      variables: set result to `4`
    control: else
      variables: set result to `3`
event: when ▶ clicked
myblocks: term mark `4.6`
looks: say (join `Mark: ` result)
```
```cpp
#include <iostream>
#include <vector>
using namespace std;

double average(const vector<int> &marks) {
    int total = 0;
    for (int m : marks) total += m;
    return (double)total / marks.size();
}

int termMark(double score) {
    if (score >= 4.5) return 5;
    if (score >= 3.5) return 4;
    if (score >= 2.5) return 3;
    return 2;
}

int main() {
    vector<int> mia = {5, 4, 5, 3, 5};
    double avg = average(mia);
    cout << "Mia: average " << avg << " -> mark " << termMark(avg) << endl;
}
```
:::

:::note Scratch blocks don’t return values
Scratch’s “My Blocks” can’t `return`. So the result is written to a shared variable (`result`) and read after the call. In C++ the return type is written before the function name: `double`, `int`; if nothing is returned, `void`.
:::

## Detailed explanation of the code

- `average()` only **calculates and returns** — it prints nothing. That’s why we could reuse it for each student and for the class average.
- The several `return`s in `term_mark()` — as soon as a condition holds, the function ends, so there’s no need for `elif`.
- The last `return 2` is the “fallback” answer when no condition holds. Without it, the function would return `None`.
- `avg = average(marks)` — we **stored** the result because it is needed in two places: for printing and for passing to `term_mark()`. Calculate once, use many times.
- `term_mark(average(m))` — a nested call: the inner function runs first, and its result becomes the argument of the outer one.
- `[ ... for m in register.values()]` builds a list of every student’s term mark; its average is also calculated with `average()`.

## Practice exercises

1. **print → return.** Rewrite this function to use `return`, then use it to find the total area of three circles: `def area(r): print(3.14 * r * r)`.
2. **Longest word.** `longest(sentence)` should **return** the longest word in a sentence. Store the result in a variable and print it together with its length.
3. **Temperature converter.** Write `c_to_f(c)` and `f_to_c(f)` (`F = C × 9/5 + 32`). Call them one after the other (`f_to_c(c_to_f(25))`) and check that you get the starting value back.

:::quiz
? Given `def f(): print(5)`, what is `x` after `x = f()`?
- 5
+ `None`
- `"5"`
- An error
> `print` only shows the value on screen; since there is no `return`, the function returns `None`.
? What happens to the rest of a function’s lines after `return` runs?
- They run
+ They don’t run — the function ends
- Only the `print`s run
- An error occurs
> `return` ends the function immediately and gives the value back to the caller.
? Given `def double(x): return x * 2`, what is `double(double(3)) + 1`?
- 7
- 12
+ 13
- 10
> First `double(3) = 6`, then `double(6) = 12`, and finally `12 + 1 = 13`.
:::
