Now we know how to compare. The next step is to teach the program to **do different things** depending on the result. For that we use `if`, `elif` (else if), and `else`.

## The if statement

```python-run
temperature = 30
if temperature > 25:
    print("It’s hot today!")
    print("Drink plenty of water.")
print("End of the weather report.")
```

Notice the structure:

1. A **condition** goes after `if`.
2. The line ends with a **colon** `:`.
3. The lines that run when the condition is true are indented by **4 spaces**.
4. An unindented line does not depend on the condition — it always runs.

:::warning Indentation is a Python rule
Other languages mark blocks with `{ }` brackets; Python uses **indentation**. Get it wrong and you’ll see `IndentationError`.
:::

## if … else

To do something else when the condition is false, add `else`:

```python-run
n = int(input("Enter a number: "))
if n >= 0:
    print("Positive or zero")
else:
    print("Negative")
```

## if … elif … else

For more than two options, use `elif`. Python checks the conditions **from top to bottom** and runs the **first** true one — it doesn’t even look at the rest.

Change the score in the animation and watch which conditions are checked:

::: widget grade-checker

:::tabs
```python-run
score = 78
if score >= 86:
    print("5 - Excellent")
elif score >= 71:
    print("4 - Good")
elif score >= 56:
    print("3 - Fair")
else:
    print("2 - Poor")
```
```scratch
event: when ▶ clicked
variables: set score to `78`
control: if score > 85 then
  looks: say `5 - Excellent`
control: else
  control: if score > 70 then
    looks: say `4 - Good`
  control: else
    looks: say `3 or 2`
```
```cpp
#include <iostream>
int main() {
    int score = 78;
    if (score >= 86)      std::cout << "5 - Excellent";
    else if (score >= 71) std::cout << "4 - Good";
    else if (score >= 56) std::cout << "3 - Fair";
    else                  std::cout << "2 - Poor";
}
```
```javascript
let score = 78;
if (score >= 86)      console.log("5 - Excellent");
else if (score >= 71) console.log("4 - Good");
else if (score >= 56) console.log("3 - Fair");
else                  console.log("2 - Poor");
```
:::

:::tip Why does the order matter?
If we put `score >= 56` first, a student with 95 points would get “Fair” — because 95 ≥ 56 is true and Python stops checking. So start with the **strictest** condition.
:::

## Nested conditions

You can put an `if` inside another `if`. Every inner level is indented 4 more spaces.

```python-run
login = "sam"
password = "12345"
if login == "sam":
    if password == "12345":
        print("Welcome, Sam!")
    else:
        print("Wrong password")
else:
    print("No such user")
```

A nested condition can often be simplified with `and`: `if login == "sam" and password == "12345":`.

## Exercises

1. Read a number and say whether it is even or odd.
2. Read a temperature: below 0 — “Ice”, 0–20 — “Cool”, 21–30 — “Warm”, above 30 — “Hot”.
3. Read three numbers and find the largest (without `max()`).
4. A simple calculator: read two numbers and an operator (`+`, `-`, `*`, `/`) and print the result. Don’t forget to check for division by zero!

:::quiz
? With `score = 90`, what does the grading program print?
+ 5 - Excellent
- 4 - Good
- 5 - Excellent and 4 - Good
> Only the first true condition runs; the rest are skipped.
? Which character must end an `if` line?
- ;
+ :
- .
- )
? What’s wrong with: `if x > 5` (new line) `print(x)`?
- Nothing
+ The colon is missing and print is not indented
- print should be Print
> Correct: `if x > 5:` and then `print(x)` indented by 4 spaces.
:::
