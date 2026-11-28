In the previous lesson we learned how to create lists and use their methods. Now let’s look “under the hood”: how a list is stored in memory, why both variables change together after `b = a`, and how to store a table as a **list of lists**.

## Theory

### A list is an ordered, changeable container

A **list** is a container that stores values **in order**. It has four main properties:

| Property | Meaning | Example |
|---|---|---|
| **Ordered** | Items stay in the order they were added | `[3, 1, 2]` and `[1, 2, 3]` are different lists |
| **Mutable** | It can be changed after it is created | `a[0] = 10`, `a.append(5)` |
| **Allows duplicates** | The same value can appear many times | `[5, 5, 5]` |
| **Mixed types** | Values of different types can be mixed | `["Mia", 12, True]` |

### Lists vs strings

A string is also a sequence of characters, and indexes and `len()` work on it too. The key difference: **a string cannot be changed**, but a list can.

```python
word = "cat"
# word[0] = "b"     → TypeError: strings are immutable
letters = list(word)  # ['c', 'a', 't']
letters[0] = "b"      # allowed
print("".join(letters))  # bat
```

### A variable is a label stuck on a value

In Python a variable does not hold the list itself — it holds a **reference** to it. Think of it as a label stuck onto the list. Writing `b = a` does not create a new list — it sticks a **second label** onto the same list.

:::warning Two names — one list
```python
a = [1, 2, 3]
b = a
b.append(4)
print(a)   # [1, 2, 3, 4] — a changed too!
```
If you need an independent copy, write `b = a.copy()` or `b = a[:]`.
:::

### A list of lists (two-dimensional list)

A list item can itself be a list. This gives you a **table** (a matrix): the outer list holds the rows, and the inner lists hold the columns. `table[1][2]` is row 1, column 2 (indexes start at 0).

## Real-life example: a class register

A teacher wants to store three students’ marks in three subjects. Creating a separate variable for every student is awkward. Instead, we make a **list of names** and a **table of marks**: each row of the table is one student, each column is one subject. Then we work out each student’s average mark.

## Flowchart

```mermaid
flowchart TD
    A(["Start"]) --> B["names and the marks table"]
    B --> C["i = 0"]
    C --> D{"i < len(names) ?"}
    D -- "No" --> Z(["End"])
    D -- "Yes" --> E["row = marks[i]"]
    E --> F["avg = sum(row) / len(row)"]
    F --> G[/"print names[i] and avg"/]
    G --> H["i = i + 1"]
    H --> D
```

## Code in three languages

:::tabs
```python-run
names = ["Mia", "Leo", "Zara"]
#        maths physics English
marks = [[5, 4, 5],
         [4, 5, 5],
         [3, 4, 4]]

for i in range(len(names)):
    row = marks[i]
    avg = sum(row) / len(row)
    print(f"{names[i]:5} → {row}  average: {avg:.2f}")

print("Leo in physics:", marks[1][1])

# Reference vs copy
a = [1, 2, 3]
b = a          # one list, two names
c = a.copy()   # independent copy
b.append(4)
print("a =", a, " c =", c)
```
```scratch
event: when ▶ clicked
variables: delete all of names
variables: add `Mia` to names
variables: add `Leo` to names
variables: delete all of marks
variables: add `5 4 5` to marks
variables: add `4 5 5` to marks
variables: set i to `1`
control: repeat (length of names)
  looks: say (join (item i of names) (item i of marks)) for `2` seconds
  variables: change i by `1`
```
```cpp
#include <iostream>
#include <vector>
#include <string>
using namespace std;

int main() {
    vector<string> names = {"Mia", "Leo", "Zara"};
    vector<vector<int>> marks = {{5, 4, 5}, {4, 5, 5}, {3, 4, 4}};

    for (size_t i = 0; i < names.size(); i++) {
        int total = 0;
        for (int m : marks[i]) total += m;
        double avg = (double)total / marks[i].size();
        cout << names[i] << ": average " << avg << endl;
    }
    cout << "Leo in physics: " << marks[1][1] << endl;

    vector<int> a = {1, 2, 3};
    vector<int> c = a;   // in C++, = makes a copy!
    c.push_back(4);
    cout << "a size: " << a.size() << ", c size: " << c.size() << endl;
}
```
:::

:::note Scratch has no 2D lists
Scratch lists are one-dimensional only. To store a table, you can save each row as text (`"5 4 5"`) or make a separate list for each subject (`maths`, `physics`, …).
:::

## Detailed explanation of the code

- `marks` is an outer list made of three inner lists. Writing it in columns makes the table easy to read; Python ignores line breaks inside brackets.
- `for i in range(len(names))` — a loop over indexes. We need `names[i]` and `marks[i]` at the same time, so we loop over indexes rather than items.
- `sum(row) / len(row)` — the average. `sum()` adds up the items of a list.
- `f"{names[i]:5}"` pads the name to 5 characters; `{avg:.2f}` shows 2 decimal places.
- `marks[1][1]` — first `marks[1]` (Leo’s row `[4, 5, 5]`), then its item `[1]` (`5`).
- After `b = a`, `b.append(4)` changes `a` too, while `c = a.copy()` stays the same. **Note:** in C++, assigning a `vector` with `=` does the opposite and makes a **copy** — languages differ here.

:::tip Creating lists quickly
`[0] * 5` → `[0, 0, 0, 0, 0]`. A list comprehension: `[x * x for x in range(5)]` → `[0, 1, 4, 9, 16]`. For a 2D table write `[[0] * 3 for _ in range(3)]` — `[[0] * 3] * 3` creates three references to the same row!
:::

## Practice exercises

1. **Reference experiment.** Create `a = [1, 2, 3]`. Write `b = a` and `c = a[:]`, then run `a[0] = 100`. Print all three lists and explain the result in your own words.
2. **Weekly temperature table.** Store the temperatures of 3 cities over 7 days in a two-dimensional list. For each city, print the warmest day (`max`) and the average temperature, then find the city that was warmest over the week.
3. **String to list.** The user types a word. Turn it into a list of letters with `list()`, swap the first and last letters, and join it back into a string with `"".join()` (`"dog"` → `"god"`).

:::quiz
? After `a = [1, 2]`, `b = a`, `b.append(3)`, what does `print(a)` show?
- `[1, 2]`
+ `[1, 2, 3]`
- `[3]`
- An error
> `b = a` does not make a copy: both names point to the same list.
? If `m = [[1, 2], [3, 4]]`, what is `m[1][0]`?
- 1
- 2
+ 3
- 4
> `m[1]` is the second row `[3, 4]`, and its item `[0]` is `3`.
? Which one creates an **independent copy** of a list?
- `b = a`
+ `b = a.copy()`
- `b == a`
- `b = [a]`
> `copy()` (or `a[:]`) creates a new list; `b = a` only gives it a second name.
:::
