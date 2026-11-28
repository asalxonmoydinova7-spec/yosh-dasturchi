Now it’s time to turn an algorithm into a real program. The first and most used Python command is `print()`. It **shows** whatever is inside the brackets **on the screen**.

## The print() function

```python-run
print("Hello, world!")
print("I am learning Python")
print(2026)
```

Notice:

- Text goes inside **quotes**: `"Hello"` or `'Hello'`.
- Numbers are written without quotes: `2026`.
- Each `print()` starts on a **new line**.
- A program runs from top to bottom, line by line.

### Printing several values

You can put several values inside `print()`, separated by commas — a space is added between them automatically.

```python-run
print("I am", 12, "years old")
print("2 + 3 =", 2 + 3)
```

Look at the second line: `2 + 3 =` in quotes is plain text, while `2 + 3` without quotes is **calculated** and prints 5.

## In different languages

:::tabs
```python-run
print("Hello!")
print("My name is Sam")
```
```scratch
event: when ▶ clicked
looks: say `Hello!` for `2` seconds
looks: say `My name is Sam` for `2` seconds
```
```cpp
#include <iostream>
using namespace std;
int main() {
    cout << "Hello!" << endl;
    cout << "My name is Sam" << endl;
    return 0;
}
```
```javascript
console.log("Hello!");
console.log("My name is Sam");
```
:::

The Python program is just two lines; C++ needs extra “service” lines. That is why Python is a comfortable first language.

## Comments

Text after the `#` sign is a **comment**. Python ignores it — comments are written for people.

```python-run
# This program prints information about a student
print("Name: Mia")      # name
print("Class: 6-B")     # class
# print("This line is not executed")
```

## Special characters

| Code | Meaning | Example | Result |
|---|---|---|---|
| `\n` | New line | `print("A\nB")` | A and B on separate lines |
| `sep=` | Separator between values | `print(1, 2, 3, sep="-")` | `1-2-3` |
| `end=` | What goes at the end | `print("A", end="!")` | `A!` |

```python-run
print("Line 1\nLine 2")
print(25, 11, 2026, sep=".")
print("Loading", end="...")
print(" done!")
```

## Common mistakes

Beginners often make these mistakes. Run the code, read the error message, and fix it.

| Wrong | Problem | Right |
|---|---|---|
| `print("Hello)` | Quote not closed | `print("Hello")` |
| `Print("Hello")` | Capital letter — Python cares | `print("Hello")` |
| `print Hello` | No brackets or quotes | `print("Hello")` |
| `print("Hello"` | Bracket not closed | `print("Hello")` |

```python-run
Print("There is a mistake here")
```

:::warning Capital and small letters
To Python, `print`, `Print`, and `PRINT` are three different words. Commands are always written in lowercase.
:::

## Exercises

1. Print 3 lines about yourself: name, age, favourite subject.
2. Use one `print()` and `\n` to draw a triangle: `*` on the first line, `**` on the second, `***` on the third.
3. Use `sep=` to print today’s date as `25/11/2026`.
4. Use Python as a calculator: what is `print(125 * 8)`?

:::quiz
? What does `print("3 + 4")` show?
- 7
+ 3 + 4
- An error
> Everything inside quotes is shown as plain text.
? What does `print(3 + 4)` show?
+ 7
- 3 + 4
- 34
? Which line does Python NOT run?
- `print("# hello")`
+ `# print("hello")`
- `print("hello") # comment`
> A line starting with `#` is a comment. In the first option, `#` is inside quotes, so it is part of the text.
:::
