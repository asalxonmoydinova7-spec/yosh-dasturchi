In a shop, apples are sold by the kilo, notebooks by the piece, and drinks by the litre. A computer also sorts data into types, because different things can be done with different types: numbers can be added, text can be split into letters.

## The main types

The four most common types in Python:

| Type | Name | Examples | Used for |
|---|---|---|---|
| `int` | Whole number | `12`, `-5`, `0`, `2026` | age, count, score |
| `float` | Decimal number | `3.14`, `-0.5`, `36.6` | price, temperature, height |
| `str` | Text (string) | `"hello"`, `'A'`, `"123"` | name, message, password |
| `bool` | Boolean | `True`, `False` | is the game over? is the door open? |

:::warning "42" and 42 are different!
Digits inside quotes are **text**. `"42"` is a str, `42` is an int. This causes lots of mistakes.
:::

## The type() function

`type()` tells you the type of a value. Type any value into the animation below and see its type.

::: widget type-checker

Now check it in Python yourself:

```python-run
print(type(15))
print(type(15.0))
print(type("15"))
print(type(True))
```

## Operations with types

The same operator works differently for different types:

```python-run
print(5 + 3)        # adds numbers → 8
print("5" + "3")    # joins text → 53
print("ha" * 3)     # repeats text → hahaha
```

But you can’t add text and a number — Python gets confused:

```python-run
age = 12
print("I am " + age + " years old")
```

Read the error message. To fix it, turn the number into text.

## Converting types

| Function | What it does | Example | Result |
|---|---|---|---|
| `int()` | To a whole number | `int("25")`, `int(7.9)` | `25`, `7` |
| `float()` | To a decimal | `float("2.5")`, `float(3)` | `2.5`, `3.0` |
| `str()` | To text | `str(100)` | `"100"` |
| `bool()` | To a Boolean | `bool(0)`, `bool(5)` | `False`, `True` |

```python-run
age = 12
print("I am " + str(age) + " years old")
print(int("7") + int("3"))
print(int(9.99))   # the decimal part is dropped
```

## In different languages

:::tabs
```python-run
name = "Sam"       # str
age = 13           # int
height = 1.58      # float
student = True     # bool
print(name, age, height, student)
```
```cpp
#include <iostream>
#include <string>
int main() {
    std::string name = "Sam";
    int age = 13;
    double height = 1.58;
    bool student = true;
    std::cout << name << " " << age << " " << height << " " << student;
}
```
```javascript
let name = "Sam";     // string
let age = 13;         // number
let height = 1.58;    // number
let student = true;   // boolean
console.log(name, age, height, student);
```
:::

:::note
JavaScript doesn’t separate `int` and `float` — both are `number`. In C++, `true` prints as `1`.
:::

## Exercises

1. Create four variables, each of a different type, and check them with `type()`.
2. Predict `"10" * 3` and `10 * 3`, then check.
3. Why does `int("hello")` give an error?
4. Using `price = "15000"` (text), calculate the cost of 3 items.

:::quiz
? What does `type(3.0)` return?
- int
+ float
- str
- bool
> A number with a dot is a float, even if the decimal part is 0.
? What is `"7" + "7"`?
- 14
+ "77"
- An error
> The two strings are joined (concatenation).
? Which one is a bool value?
- "True"
- true
+ True
- 1.0
> In Python, True has a capital letter and no quotes.
:::
