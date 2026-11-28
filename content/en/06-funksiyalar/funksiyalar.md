You have already used lots of functions: `print()`, `input()`, `len()`, `range()`. Python’s creators wrote them for you. Now you’ll learn to create **your own functions**.

## What is a function?

A **function** is a named piece of code that you call when you need it. Think of it as a **machine**: you give it something (input), it works, and it gives back a result (output).

::: widget function-machine

Why do we need functions?

- **No repetition.** Instead of writing the same code in 10 places, put it in a function once and call it 10 times.
- **Order.** A big program is split into small, understandable parts.
- **Easy fixes.** Fix a mistake in one place — it’s fixed everywhere.

## Creating a function: def

```python-run
def greet():
    print("Good morning!")
    print("Welcome to the lesson!")

greet()
greet()
```

1. The word `def` (*define*) shows that a function is being created.
2. Then come the name and brackets `()`, ending with a colon `:`.
3. The body of the function is indented by 4 spaces.
4. A function **does not run** when it is created — only when it is **called** by name.

## Parameters

To pass data into a function, write **parameters** in the brackets:

```python-run
def greet(name, grade):
    print("Hello,", name + "!", "Grade", grade, "student")

greet("Mia", 7)
greet("Sam", 9)
```

The values given in the call (`"Mia"`, `7`) are called **arguments**. They go into the parameters in order.

## return — giving back a result

`print()` only shows a result on the screen. `return` **sends the result back to where the function was called** — you can store it in a variable or use it in another calculation.

:::tabs
```python-run
def square(n):
    return n * n

a = square(4)
b = square(3)
print(a + b)
print(square(square(2)))
```
```scratch
myblocks: define square (n)
  variables: set result to (n * n)
event: when ▶ clicked
myblocks: square `4`
looks: say result
```
```cpp
#include <iostream>
int square(int n) {
    return n * n;
}
int main() {
    std::cout << square(4) + square(3);
}
```
```javascript
function square(n) {
  return n * n;
}
console.log(square(4) + square(3));
```
:::

:::note “My Blocks” in Scratch
The pink “My Blocks” section in Scratch is exactly functions. But Scratch blocks can’t return a value, so you have to store the result in a variable.
:::

### What if there is no return?

```python-run
def add(a, b):
    a + b          # no return!

result = add(2, 3)
print(result)
```

`None` is printed — it means “nothing”. The result was calculated but never returned. Fix it with `return a + b`.

## Default parameter values

```python-run
def power(base, exponent=2):
    return base ** exponent

print(power(5))      # 25 — the exponent defaults to 2
print(power(2, 10))  # 1024
```

## Local variables

Variables created inside a function live **only inside the function**. When the function ends, they disappear:

```python-run
def calculate():
    inner = 100
    print("Inside:", inner)

calculate()
print(inner)   # error: this name doesn’t exist outside
```

## Exercises

1. Write `perimeter(a, b)` that returns the perimeter of a rectangle.
2. `is_even(n)` returns `True` if the number is even, otherwise `False`.
3. `largest(numbers)` returns the largest number in a list (with a loop, no `max()`).
4. `mark(score)` turns a 0–100 score into a 2–5 mark (move the chapter 3 code into a function).

:::quiz
? Which keyword creates a function?
- function
+ def
- func
- create
? What does `return` do?
- Shows the result on screen
+ Sends the result back to where the function was called
- Stops the program
> `print` shows a value; `return` gives it back so you can use it later.
? If `def f(x): return x + 1`, what is `f(f(3))`?
- 4
+ 5
- 6
- An error
> First f(3) = 4, then f(4) = 5.
:::
