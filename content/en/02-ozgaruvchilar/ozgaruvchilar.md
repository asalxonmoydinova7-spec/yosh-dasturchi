When you play a game, the screen shows your score, the lives you have left, and the level number. These values change during the game. Where does the program keep them? The answer: in **variables**.

## What is a variable?

A **variable** is a **named box** in the computer’s memory. You put a value into the box, then read it by name or replace it with another value.

```python-run
age = 12
name = "Mia"
print(name, age)
```

Two boxes were created: the box `age` holds the number `12`, and the box `name` holds the text `"Mia"`.

Watch, step by step, how each line changes the boxes in memory:

::: widget variable-box

## Assignment (=)

The `=` sign is not the “equals” from maths! In Python it means **“put the value on the right into the box on the left”**. That’s why this line is meaningless in maths but very useful in programming:

```python-run
score = 10
score = score + 5
print(score)
```

Python runs that line like this:

1. First the **right side** is calculated: take 10 from the `score` box and add 5 → 15.
2. The result is written into `score`. The old value (10) is erased.

### Shortcuts

| Full form | Short form | Meaning |
|---|---|---|
| `x = x + 1` | `x += 1` | increase by 1 |
| `x = x - 3` | `x -= 3` | decrease by 3 |
| `x = x * 2` | `x *= 2` | double |

## In different languages

:::tabs
```python-run
score = 0
score = score + 10
print("Score:", score)
```
```scratch
event: when ▶ clicked
variables: set score to `0`
variables: change score by `10`
looks: say (join `Score: ` score)
```
```cpp
#include <iostream>
int main() {
    int score = 0;
    score = score + 10;
    std::cout << "Score: " << score;
}
```
```javascript
let score = 0;
score = score + 10;
console.log("Score:", score);
```
:::

:::note C++ vs Python
In C++ you must write the type of a variable (`int` — whole number) when you create it. Python works out the type from the value.
:::

## Naming rules

| Rule | Right | Wrong |
|---|---|---|
| Starts with a letter or `_` | `mark1`, `_count` | `1mark` |
| Only letters, digits, and `_` | `my_age` | `my age`, `age!` |
| Case matters | `Name` and `name` are different | — |
| Not a Python keyword | `grade` | `if`, `for`, `print` |

:::tip A good name is half the solution
Give variables meaningful names: `price` instead of `a`, `count` instead of `b`. You will thank yourself a month later!
:::

## Swapping two variables

To swap the juice in two glasses you need a third, empty glass. Programs work the same way:

```python-run
a = "apple"
b = "plum"
temp = a
a = b
b = temp
print(a, b)
```

In Python you can also do it in one line: `a, b = b, a`.

## Exercises

1. Create `first_name`, `last_name`, and `grade`, then print them with one `print()`.
2. Start with `lives = 3`. The player loses one life, then finds two. Calculate the result.
3. What does this print? Think first, then check: `x = 5`, `y = x`, `x = 8`, `print(y)`.
4. Swap two numbers with `a, b = b, a`.

:::quiz
? If `x = 4` and then `x = x * 3`, what is x?
- 4
- 7
+ 12
- 43
> First the right side: 4 * 3 = 12, then the result goes into x.
? Which name is valid for a variable?
- `2grade`
- `my name`
+ `score_count`
- `for`
? What does `=` mean in Python?
- Check whether two values are equal
+ Put a value into a variable
- Add two numbers
> To check equality, use `==` (chapter 3).
:::
