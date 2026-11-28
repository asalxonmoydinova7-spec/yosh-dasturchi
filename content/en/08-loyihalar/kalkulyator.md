The calculator on your phone looks simple, but it is very “smart”: it doesn’t break when you press the wrong key, it says “Error” when you divide by zero, and it lets you use a result in the next step. In this project lesson we build a **smart calculator** like that. It uses almost everything from earlier chapters: variables and `input()` (chapter 2), conditions and `match` (chapter 3), the `while` loop (chapter 4), dictionaries (chapter 10), and functions (chapter 6).

## The logic of choosing an operation

### Breaking the problem into parts

A big program is hard to write all at once. We split it into small, independent parts:

1. **Input:** get the first number, the operator, and the second number from the user.
2. **Validation:** is the number really a number? Do we know this operator?
3. **Calculation:** do the right operation depending on the operator.
4. **Output:** show the result neatly.
5. **Repeat:** ask again until the user says “quit”.

### Three ways to choose the operation

| Way | Code | When it fits |
|---|---|---|
| An `if / elif` chain | `if op == "+": ...` `elif op == "-": ...` | When there are few operations |
| `match / case` | `case "+": ...` | Many options, easy to read (lesson 3.3) |
| Dictionary + functions | `OPERATIONS[op](a, b)` | The easiest way to add a new operation |

The third way is the “smartest”: operations are stored in a dictionary — **key: the operator, value: a function**. Adding a new operation takes just one more line in the dictionary.

```python-run
def add(a, b): return a + b
def sub(a, b): return a - b

OPERATIONS = {"+": add, "-": sub, "*": lambda a, b: a * b}
print(OPERATIONS["+"](7, 3))   # 10
print(OPERATIONS["*"](7, 3))   # 21
print("%" in OPERATIONS)       # False — no such operation
```

`lambda a, b: a * b` is a short nameless function; it’s the same as `def mul(a, b): return a * b`.

## Preventing division by zero

### Errors “break” the program

Two errors can stop the calculator:

| Situation | Error | Cause |
|---|---|---|
| `10 / 0` | `ZeroDivisionError` | You can’t divide by zero in maths |
| `float("five")` | `ValueError` | Text can’t be turned into a number |

### Two ways to protect the program

**1. Check first (`if`):** before doing the operation, check for the dangerous case.

```python
if op == "/" and b == 0:
    print("You can't divide by zero!")
```

**2. Catch the error (`try / except`):** put the risky code inside `try`; if an error happens, the program doesn’t stop — the `except` block runs instead.

```python-run
for text in ["12", "3.5", "five", "0"]:
    try:
        number = float(text)
        print(f"{text!r} → number: {number}, 100 / number = {100 / number}")
    except ValueError:
        print(f"{text!r} → that's not a number!")
    except ZeroDivisionError:
        print(f"{text!r} → you can't divide by zero!")
```

:::tip Which is better?
For cases you can predict exactly (`b == 0`), use `if`. For cases that are hard to check in advance (we don’t know what the user will type), use `try / except`. Real programs use both together.
:::

:::warning Don’t silently swallow every error
`except:` (with no type) catches every error — it even hides bugs in your own code. Always name the exact error type: `except ValueError:`.
:::

## Real-life example: a shopkeeper’s calculator

A shopkeeper does sums all day: adds up prices, takes off discounts, splits a total between customers. They need a calculator that runs **without stopping**, doesn’t “break” on bad input, and **remembers** the last result (the word `ans` means the previous answer).

## Flowchart

```mermaid
flowchart TD
    A(["Start"]) --> B[/"input a, op, b"/]
    B --> C{"op == quit?"}
    C -- "Yes" --> Z(["End"])
    C -- "No" --> D{"are a and b numbers?"}
    D -- "No" --> E[/"Error: enter a number"/]
    D -- "Yes" --> F{"is op in the dictionary?"}
    F -- "No" --> G[/"Unknown operation"/]
    F -- "Yes" --> H{"op == / and b == 0 ?"}
    H -- "Yes" --> I[/"Can't divide by zero"/]
    H -- "No" --> J["result = OPERATIONS[op](a, b)"]
    J --> K[/"print result, ans = result"/]
    E --> B
    G --> B
    I --> B
    K --> B
```

## Code in three languages

:::tabs
```python-run
OPERATIONS = {
    "+": lambda a, b: a + b,
    "-": lambda a, b: a - b,
    "*": lambda a, b: a * b,
    "/": lambda a, b: a / b,
    "**": lambda a, b: a ** b,
    "%": lambda a, b: a % b,
}

def get_number(text, ans):
    if text.strip().lower() == "ans":   # the previous result
        return ans
    return float(text)                  # may raise ValueError

def calculate(a, op, b):
    if op not in OPERATIONS:
        return None, f"Unknown operation: {op}"
    if op in ("/", "%") and b == 0:
        return None, "You can't divide by zero!"
    return OPERATIONS[op](a, b), None

ans = 0
print("Smart calculator. Operations:", " ".join(OPERATIONS), "| quit: q")
while True:
    op = input("Operation (+ - * / ** % or q): ").strip()
    if op == "q":
        print("Bye!")
        break
    try:
        a = get_number(input("First number (or ans): "), ans)
        b = get_number(input("Second number (or ans): "), ans)
    except ValueError:
        print("⚠️ Please enter a number.")
        continue
    result, error = calculate(a, op, b)
    if error:
        print("⚠️", error)
    else:
        ans = result
        print(f"✅ {a:g} {op} {b:g} = {result:g}")
```
```scratch
event: when ▶ clicked
control: forever
  sensing: ask `First number?` and wait
  variables: set a to (answer)
  sensing: ask `Operation (+ - * /)?` and wait
  variables: set op to (answer)
  sensing: ask `Second number?` and wait
  variables: set b to (answer)
  control: if ((op = `/`) and (b = `0`)) then
    looks: say `You can't divide by zero!` for `2` seconds
  control: else
    control: if (op = `+`) then
      looks: say ((a) + (b)) for `2` seconds
    control: if (op = `*`) then
      looks: say ((a) * (b)) for `2` seconds
```
```cpp
#include <iostream>
using namespace std;

int main() {
    double a, b;
    char op;
    cout << "Enter a sum (e.g. 8 / 2), quit: 0 q 0" << endl;
    while (cin >> a >> op >> b) {
        if (op == 'q') break;
        switch (op) {                    // C++'s version of match
            case '+': cout << a + b << endl; break;
            case '-': cout << a - b << endl; break;
            case '*': cout << a * b << endl; break;
            case '/':
                if (b == 0) cout << "You can't divide by zero!" << endl;
                else cout << a / b << endl;
                break;
            default: cout << "Unknown operation: " << op << endl;
        }
    }
    if (cin.fail()) cout << "Not a number - program finished." << endl;
}
```
:::

:::note Differences between languages
C++ uses `switch` instead of `match`; every `case` must end with `break`, otherwise the next `case` runs as well. In C++, dividing an integer by zero crashes the whole program, so the check matters even more. In Scratch, dividing by zero gives no error — you get `Infinity`.
:::

## Detailed explanation of the code

- The `OPERATIONS` dictionary is the “heart” of the calculator. The key is the operator and the value is a `lambda` function. Adding `"**"` (power) and `"%"` (remainder) took just two lines.
- `get_number()` turns the typed text into a number and replaces the word `ans` with the previous result. It doesn’t catch the `ValueError` from `float()` itself — the error is caught where it’s called (inside `try`).
- `calculate()` returns **two values**: `(result, error)` (lesson 6.3). If there is an error, the result is `None`; otherwise the error is `None` — the calling code checks which one is there.
- `if op in ("/", "%") and b == 0` checks for division by zero **beforehand**: we never even reach the calculation.
- `while True:` + `break` — an endless loop that stops when the user types `q`. `continue` restarts the loop after bad input.
- `{a:g}` prints a number “without extra zeros”: `8` instead of `8.0`, while `2.5` stays `2.5`.
- In the browser, `input()` opens a separate box each time — feel free to “chat” with the calculator.

## Practice exercises

1. **New operations.** Add `"//"` (whole-number division), `"max"`, and `"min"` to the calculator. For `"sqrt"`, don’t ask for a second number (`math.sqrt`, lesson 6.4), and show an error for negative numbers.
2. **History.** Save every successful calculation in a `history` list as `"8 / 2 = 4"`. The `h` operation prints the whole history with numbers (`enumerate`), and `c` clears it.
3. **One-line input.** Let the user type the whole sum on one line: `12.5 * 4`. Split it into three parts with `split()`. If there aren’t exactly 3 parts or the numbers are invalid, print a clear message.

:::quiz
? What error does Python raise for `10 / 0`?
- `ValueError`
+ `ZeroDivisionError`
- `TypeError`
- None, it prints 0
> Division by zero is undefined in maths, so Python raises `ZeroDivisionError`.
? What does `try: n = float("hello") except ValueError: print("Error")` print?
+ `Error`
- `hello`
- `0.0`
- The program stops
> `float("hello")` raises `ValueError`, which is caught by the `except ValueError` block.
? Given `OPERATIONS = {"+": lambda a, b: a + b}`, what is `OPERATIONS["+"](2, 3)`?
- `"2+3"`
- `23`
+ `5`
- `KeyError`
> The function is taken from the dictionary by the key `"+"` and called with the arguments `(2, 3)`.
:::
