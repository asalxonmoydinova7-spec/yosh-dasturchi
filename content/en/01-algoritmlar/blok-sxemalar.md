You can write an algorithm in words, but long algorithms get confusing. That is why programmers also draw algorithms as **pictures**. Such a picture is called a **flowchart**.

## Flowchart symbols

Every shape in a flowchart has its own meaning, and the shapes are joined by arrows. An arrow shows which step comes next.

| Shape | Name | Meaning |
|---|---|---|
| ⬭ Oval | Start / End | The beginning and end of the algorithm |
| ▱ Parallelogram | Input / Output | Reading data or showing it on screen |
| ▭ Rectangle | Process | A calculation or assignment |
| ◇ Diamond | Decision | A yes/no question |

## Types of algorithms

All algorithms are built from three basic structures.

### Linear algorithm

Steps happen one after another with no choices. For example, the area of a rectangle: *input a → input b → S = a × b → output S*.

### Branching algorithm

One of two paths is chosen depending on a condition. For example: “Is it raining? **Yes** — take an umbrella. **No** — go without.” In a flowchart this is a diamond.

The animation below runs an algorithm that checks whether a number is even or odd. Try different numbers and watch how the path changes.

::: widget flowchart

:::note What does % mean?
`n % 2` is **the remainder when n is divided by 2**. Even numbers leave 0, odd numbers leave 1. For example, `7 % 2 = 1` and `10 % 2 = 0`.
:::

### Looping algorithm

Some steps repeat until a condition is met. For example: “If the bucket isn’t full, pour one more cup of water.” In a flowchart the arrow goes back up and forms a loop. We study loops in chapter 4.

## From flowchart to code

Here is the even/odd flowchart in different languages. Change the value of `n` in the Python version and run it.

:::tabs
```python-run
n = 7
if n % 2 == 0:
    print("Even number")
else:
    print("Odd number")
```
```scratch
event: when ▶ clicked
variables: set n to `7`
control: if n mod 2 = 0 then
  looks: say `Even number`
control: else
  looks: say `Odd number`
```
```cpp
#include <iostream>
int main() {
    int n = 7;
    if (n % 2 == 0) std::cout << "Even number";
    else std::cout << "Odd number";
}
```
```javascript
let n = 7;
if (n % 2 === 0) console.log("Even number");
else console.log("Odd number");
```
:::

The diamond (decision) became the words `if` and `else` in Python. Lines indented by 4 spaces belong to that branch. We talk about this in chapter 3.

## Exercises

1. Draw a linear flowchart for the perimeter of a square in your notebook.
2. Draw a “traffic light” flowchart as a branching algorithm: red — stop, green — go.
3. Try `0` and `-3` in the animation. Is the result right?
4. Change the Python code so that it prints “Multiple of 3” when the number divides by 3.

:::quiz
? Which shape shows a decision in a flowchart?
- Oval
- Rectangle
+ Diamond
- Parallelogram
> The question inside a diamond is answered “Yes” or “No”.
? In which algorithm do steps run one after another with no choices?
+ Linear
- Branching
- Looping
? What is `9 % 2`?
- 4
- 4.5
+ 1
- 0
> 2 fits into 9 four times, with 1 left over.
:::
