A `for` loop is handy when we know in advance how many times to repeat. Sometimes we don’t: “ask until the right password is typed”, “play until the player runs out of lives”. That’s when we use a `while` loop.

## The while loop

`while` means “**as long as**”. The loop repeats **while** the condition is true.

```python-run
n = 1
while n <= 5:
    print(n)
    n = n + 1
print("Done!")
```

How it runs:

1. The condition is checked: `1 <= 5` → True → the body runs.
2. `n` becomes 2, the condition is checked again…
3. When `n` is 6, `6 <= 5` → False → the loop stops and the next line runs.

Watch a rocket countdown — notice how the condition is checked on every pass:

::: widget while-rocket

## In different languages

:::tabs
```python-run
n = 5
while n > 0:
    print(n)
    n = n - 1
print("Liftoff!")
```
```scratch
event: when ▶ clicked
variables: set n to `5`
control: repeat until n = 0
  looks: say n for `1` seconds
  variables: change n by `-1`
looks: say `Liftoff!`
```
```cpp
#include <iostream>
int main() {
    int n = 5;
    while (n > 0) {
        std::cout << n << "\n";
        n--;
    }
    std::cout << "Liftoff!";
}
```
```javascript
let n = 5;
while (n > 0) {
  console.log(n);
  n--;
}
console.log("Liftoff!");
```
:::

:::note Scratch is different
Scratch’s “repeat until …” block **stops when the condition becomes true**. Python’s `while` **keeps going while the condition is true**. So the condition is flipped: `until n = 0` ↔ `while n > 0`.
:::

## The danger of an endless loop

If nothing inside the loop changes the condition, it never becomes `False` and the program runs **forever**:

```python
n = 1
while n <= 5:
    print(n)
    # the line n = n + 1 is missing — endless loop!
```

:::warning
The Python environment in this book stops a program automatically after 5 seconds. In Python on your computer, stop a program with **Ctrl + C**.
:::

## break and continue

| Command | What it does |
|---|---|
| `break` | Stops the loop immediately |
| `continue` | Skips the rest of this pass and goes to the next one |

```python-run
# Ask for a password: until it is right or after 3 tries
tries = 0
while True:
    password = input("Enter the password: ")
    tries += 1
    if password == "python":
        print("Access granted ✅")
        break
    if tries == 3:
        print("Out of tries ❌")
        break
    print("Wrong, try again")
```

`while True` is an endless loop on purpose; the only way out is `break`. This pattern is used a lot in games and menus.

## for or while?

| Situation | Choice |
|---|---|
| The number of repetitions is known (10 times, every list item) | `for` |
| Until something happens (password, game over) | `while` |

## Exercises

1. Use `while` to count down from 10 to 1.
2. Keep reading numbers until the user types 0, and print their sum.
3. How many times can you floor-divide 1000 by 2 before it drops below 1?
4. Find the sum of a number’s digits: `1234 → 10` (use `% 10` and `// 10`).

:::quiz
? When does a `while` loop stop?
- When the condition is True
+ When the condition is False
- After 10 repetitions
? What’s wrong here: `x = 0`, `while x < 3:`, `print(x)`?
- Nothing
+ x never changes — an endless loop
- A syntax error
> You need to increase x inside the loop, e.g. `x += 1`.
? What does `break` do?
+ Leaves the loop immediately
- Jumps to the next pass
- Restarts the program
:::
