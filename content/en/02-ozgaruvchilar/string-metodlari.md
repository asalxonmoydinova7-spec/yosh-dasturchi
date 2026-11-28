When you search your phone contacts for “mia”, it finds “MIA” and “Mia” too. When you sign up on a website, extra spaces before your name disappear by themselves. All of this is done with **string methods**. In this lesson we learn the most useful “tools” for working with text.

## What is a string?

A **string (str)** is a sequence of characters: letters, digits, spaces, and other symbols. In Python a string is written in double `"..."` or single `'...'` quotes.

Every character in a string has an **index**, and, just like in lists, indexes start **at 0**:

| Character | P | y | t | h | o | n |
|---|---|---|---|---|---|---|
| Index | 0 | 1 | 2 | 3 | 4 | 5 |
| Negative index | -6 | -5 | -4 | -3 | -2 | -1 |

### What is a method?

A **method** is a function “attached” to a value of a certain type. It is called with a dot: `value.method()`. For example, `"hello".upper()` calls the `upper` method of the string “hello”.

:::warning Strings never change!
In Python, strings are **immutable**. `name.upper()` does not change the original `name` — it returns a **new string**. To keep the result, store it in a variable: `name = name.upper()`.
:::

## The most common methods

| Method | What it does | Example | Result |
|---|---|---|---|
| `upper()` | All letters uppercase | `"hello".upper()` | `"HELLO"` |
| `lower()` | All letters lowercase | `"HeLLo".lower()` | `"hello"` |
| `capitalize()` | First letter uppercase | `"mia".capitalize()` | `"Mia"` |
| `title()` | Every word starts uppercase | `"mia smith".title()` | `"Mia Smith"` |
| `strip()` | Removes spaces at both ends | `"  hi  ".strip()` | `"hi"` |
| `replace(a, b)` | Replaces `a` with `b` | `"cat".replace("c", "b")` | `"bat"` |
| `split(x)` | Splits by `x` and returns a list | `"a,b,c".split(",")` | `["a", "b", "c"]` |
| `x.join(list)` | Glues a list together with `x` | `"-".join(["a", "b"])` | `"a-b"` |
| `find(x)` | Finds the index of `x` (`-1` if missing) | `"hello".find("l")` | `2` |
| `count(x)` | Counts how many times `x` appears | `"banana".count("a")` | `3` |
| `startswith(x)` | Does it start with `x`? | `"+44".startswith("+")` | `True` |
| `isdigit()` | Only digits? | `"2024".isdigit()` | `True` |

There is also an important function and operator: `len(string)` — the number of characters, and `x in string` — is `x` inside the string?

## Real-life example: cleaning a username

While signing up, a user typed the username `"  Mia_2012  "`. The website “cleans” it like this:

1. Removes the spaces at both ends → `"Mia_2012"`.
2. Converts it to lowercase → `"mia_2012"` (so “Mia” and “mia” count as the same username).
3. Checks the length: fewer than 4 characters is an error.
4. There must be no spaces inside.

## Flowchart

```mermaid
flowchart TD
    A(["Start"]) --> B[/"input login"/]
    B --> C["login = login.strip().lower()"]
    C --> D{"len(login) >= 4 ?"}
    D -- "No" --> E[/"Too short!"/]
    D -- "Yes" --> F{"contains a space?"}
    F -- "Yes" --> G[/"No spaces allowed!"/]
    F -- "No" --> H[/"Username accepted"/]
    E --> Z(["End"])
    G --> Z
    H --> Z
```

## Code in three languages

:::tabs
```python-run
login = "  Mia_2012  "
login = login.strip().lower()
print("Clean username:", login)
print("Length:", len(login))

if len(login) < 4:
    print("Too short!")
elif " " in login:
    print("No spaces allowed!")
else:
    print("Username accepted ✅")

name = "mia smith"
print(name.title())
print(name.upper())
print(name.replace("mia", "leo"))
print("a".join(["b", "n", "n"]))
print("apple,pear,grape".split(","))
```
```scratch
event: when ▶ clicked
sensing: ask `Enter your username` and wait
variables: set login to (answer)
control: if (length of login) < `4` then
  looks: say `Too short!`
control: else
  control: if (login contains ` ` ?) then
    looks: say `No spaces allowed!`
  control: else
    looks: say (join `Accepted: ` login)
```
```cpp
#include <iostream>
#include <string>
#include <cctype>
using namespace std;

int main() {
    string login = "  Mia_2012  ";
    // strip(): remove spaces at both ends
    size_t first = login.find_first_not_of(' ');
    size_t last = login.find_last_not_of(' ');
    login = login.substr(first, last - first + 1);
    // lower(): make every letter lowercase
    for (char &c : login) c = tolower(c);

    cout << "Clean username: " << login << endl;
    if (login.length() < 4) cout << "Too short!";
    else if (login.find(' ') != string::npos) cout << "No spaces allowed!";
    else cout << "Username accepted";
}
```
:::

:::note Strings in Scratch
Scratch has no ready-made `upper()` or `strip()` blocks, but the **Operators** category has `length of`, `letter 1 of`, `join … …`, and `… contains …?`. The other methods can be built from them with a loop.
:::

## Detailed explanation of the code

- `login.strip().lower()` is a **method chain**. First `strip()` runs and returns a new string, then `lower()` is called on that new string. The chain runs from left to right.
- `len(login)` is not a method but a **function**: it takes the string in parentheses. Spaces are characters too, so the length differs before and after `strip()`.
- `" " in login` — the `in` operator returns `True` or `False`, so it fits straight into an `if`.
- `name.replace("mia", "leo")` replaces every match. The original `name` stays the same.
- `"a".join(["b", "n", "n"])` puts `"a"` between the list items: `"banan"`. `join` is the opposite of `split`.
- In C++, `string` has no `strip` or `lower`, so we write them by hand with `find_first_not_of`, `substr`, and `tolower`. Python methods do exactly this work for us.

### Slicing works on strings too

```python-run
word = "programming"
print(word[0])      # p — the first letter
print(word[-1])     # g — the last letter
print(word[0:7])    # program
print(word[::-1])   # reversed: gnimmargorp
```

:::tip f-strings — the easiest formatting
To put variables into text, add `f` before the string: `f"Hi, {name}! You are {age} years old."` The expression in curly braces is evaluated and inserted into the text.
:::

## Practice exercises

1. **Name formatting.** Let the user type a first and last name in lowercase (for example, `"mia smith"`). Turn it into `"Mia Smith"` with `title()` and print `f"Welcome, {name}!"`.
2. **Counting vowels.** Find how many vowels (`a, e, i, o, u`) are in a sentence the user types. Hint: convert the sentence with `lower()` and use `count()` for each vowel.
3. **Palindrome check.** Does a word read the same forwards and backwards (`"level"`, `"racecar"`)? Check it with `strip()`, `lower()`, and `[::-1]`, and print the result as `True`/`False`.

:::quiz
? What is the result of `"  Hello  ".strip()`?
- `"  Hello"`
+ `"Hello"`
- `"Hello  "`
- `"hello"`
> `strip()` removes spaces at the start and end of the string and leaves the letters alone.
? `name = "mia"`, then `name.upper()` runs. What does `print(name)` show?
+ `mia`
- `MIA`
- `Mia`
- An error
> Strings are immutable: `upper()` returns a new string. To keep it, write `name = name.upper()`.
? What does `"apple,pear,grape".split(",")` return?
- `"apple pear grape"`
- `("apple", "pear", "grape")`
+ `["apple", "pear", "grape"]`
- `3`
> `split()` cuts the string and returns a **list** of the pieces.
:::
