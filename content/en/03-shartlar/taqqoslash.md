We make lots of decisions every day: “Is it cold? — I’ll wear a jacket”, “Is my homework done? — I can play”. Before each decision we **check** something. In a program, such a check is a **comparison**.

## Comparison operators

A comparison always results in `True` or `False`.

| Operator | Meaning | Example | Result |
|---|---|---|---|
| `==` | equal | `5 == 5` | `True` |
| `!=` | not equal | `5 != 3` | `True` |
| `>` | greater | `2 > 7` | `False` |
| `<` | less | `2 < 7` | `True` |
| `>=` | greater or equal | `5 >= 5` | `True` |
| `<=` | less or equal | `4 <= 3` | `False` |

Put numbers on the scales and try different operators:

::: widget compare

:::warning Don’t mix up = and ==!
`x = 5` **puts** 5 into x. `x == 5` **asks** whether x equals 5. Using a single `=` in a condition is one of the most common mistakes.
:::

```python-run
age = 13
print(age > 12)
print(age == 14)
print(age != 14)
```

### Comparing text

Text can be compared too. Capital letters matter:

```python-run
print("apple" == "apple")
print("Apple" == "apple")
print("pass123" != "pass")
```

## Logical operators: and, or, not

Sometimes one condition isn’t enough: “If it’s Saturday **and** the weather is nice, we go for a walk.” Logical operators combine conditions.

| Operator | True when | Example | Result |
|---|---|---|---|
| `and` | both are True | `5 > 3 and 2 > 1` | `True` |
| `or` | at least one is True | `5 > 9 or 2 > 1` | `True` |
| `not` | flips the condition | `not 5 > 3` | `False` |

```python-run
age = 14
height = 145
# A ride: older than 12 AND taller than 140 cm
print(age >= 12 and height >= 140)

day = "sunday"
print(day == "saturday" or day == "sunday")   # weekend?
```

### Truth table

| A | B | A and B | A or B |
|---|---|---|---|
| True | True | True | True |
| True | False | False | True |
| False | True | False | True |
| False | False | False | False |

## In different languages

:::tabs
```python-run
score = 85
print(score >= 60 and score <= 100)
```
```scratch
event: when ▶ clicked
variables: set score to `85`
looks: say < score > 59 > and < score < 101 >
```
```cpp
#include <iostream>
int main() {
    int score = 85;
    std::cout << (score >= 60 && score <= 100);  // 1 = true
}
```
```javascript
let score = 85;
console.log(score >= 60 && score <= 100);
```
:::

:::note
C++ and JavaScript use `&&` for `and`, `||` for `or`, and `!` for `not`. JavaScript checks strict equality with `===`.
:::

## Exercises

1. `n = 15`. Check that the number is greater than 10 **and** less than 20.
2. Is the number the user typed positive? Print `True`/`False`.
3. Is a year a leap year? It divides by 4 **and** not by 100, **or** it divides by 400. Check 2024, 1900, and 2000.
4. What is `not True or True`? Think first!

:::quiz
? What is `7 != 7`?
- True
+ False
- 7
- An error
> 7 equals itself, so “not equal” is false.
? What is `(3 > 1) and (2 > 5)`?
- True
+ False
> and needs both sides to be true; the second one is false.
? Which one correctly asks “is x equal to 10?”
- `x = 10`
+ `x == 10`
- `x === 10`
- `x => 10`
:::
