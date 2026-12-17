Imagine your teacher says: “Write a program that prints the numbers from 1 to 100.” Will you write 100 `print()` lines? Of course not! A computer’s greatest strength is repeating a job a thousand times without getting tired. That’s what **loops** are for.

## The for loop

A `for` loop repeats an action a **known number of times**.

```python-run
for i in range(5):
    print("Hello!")
```

It reads easily: *“for each value of i in range(5) — print Hello!”*. As a result, “Hello!” appears 5 times.

### The loop variable

`i` is the **loop variable**. On each pass it takes the next value. Watch how `i` changes and what happens on each pass:

::: widget loop-animator

Note: `range(4)` gives **0, 1, 2, 3**. Counting starts at **0**, and **4 itself is not included**.

## The range() function

| Code | Values | Note |
|---|---|---|
| `range(5)` | 0, 1, 2, 3, 4 | from 0 up to 5 (5 not included) |
| `range(1, 6)` | 1, 2, 3, 4, 5 | from 1 up to 6 |
| `range(0, 10, 2)` | 0, 2, 4, 6, 8 | step of 2 |
| `range(10, 0, -1)` | 10, 9, …, 1 | counting down |

```python-run
for n in range(1, 11):
    print(n, "x 7 =", n * 7)
```

The whole 7 times table in just 2 lines!

## In different languages

:::tabs
```python-run
for i in range(1, 6):
    print("Step", i)
```
```scratch
event: when ▶ clicked
variables: set i to `1`
control: repeat `5`
  looks: say (join `Step ` i) for `1` seconds
  variables: change i by `1`
```
```cpp
#include <iostream>
int main() {
    for (int i = 1; i < 6; i++) {
        std::cout << "Step " << i << "\n";
    }
}
```
```javascript
for (let i = 1; i < 6; i++) {
  console.log("Step", i);
}
```
:::

## Calculating a sum

One of the most important uses of loops is **adding things up**. Create a “collector” variable before the loop.

```python-run
total = 0
for n in range(1, 101):
    total = total + n
print("Sum from 1 to 100:", total)
```

:::note The story of Gauss
Young Carl Gauss is said to have solved this at school in seconds: 1+100, 2+99, 3+98… — each pair makes 101, and there are 50 pairs. 50 × 101 = 5050. The computer does 100 additions — but in a millisecond!
:::

## Looping over text

`for` works not only with numbers but with every letter of a text:

```python-run
for letter in "PYTHON":
    print(letter)
```

## A condition inside a loop

Combining loops and conditions solves much harder problems:

```python-run
for n in range(1, 21):
    if n % 3 == 0:
        print(n, "— a multiple of 3")
```

## Exercises

1. Print the even numbers from 1 to 20 (in two ways: with a `range` step and with `if`).
2. Print the times table for a number the user types.
3. Calculate the product of the numbers 1 to n (factorial). `5! = 120`.
4. Use `"*" * i` to draw a staircase of stars (5 steps).

:::quiz
? Which numbers does `range(3)` give?
+ 0, 1, 2
- 1, 2, 3
- 0, 1, 2, 3
- 3
> Counting starts at 0 and 3 itself is not included.
? How many lines does this print: `for i in range(2, 8):` `print(i)`?
- 8
- 7
+ 6
- 5
> 2, 3, 4, 5, 6, 7 — six numbers.
? What are the first and last numbers of `range(10, 0, -2)`?
+ 10 and 2
- 10 and 0
- 8 and 2
:::
