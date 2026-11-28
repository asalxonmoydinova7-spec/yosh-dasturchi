The school library had 40 visits today, but most of them were the same students coming back. The librarian wants to know **how many different students** came. Or two friends want to find out which games they **both** like. Python has a special container for problems like these — the **set**. It works like sets in maths: each item appears only **once**.

## Theory

### Creating a set

A set is written in curly braces, but unlike a dictionary it holds plain values, not `key: value` pairs:

```python
colors = {"red", "green", "blue"}
numbers = set([1, 2, 2, 3, 3, 3])   # {1, 2, 3} — duplicates disappear
empty = set()                       # an empty set ( {} is an empty DICTIONARY! )
```

### Properties of a set

| Property | Meaning |
|---|---|
| **No duplicates** | Even if you add the same value twice, only one stays |
| **Unordered** | Items have no fixed position — **indexes don’t work** (`s[0]` is an error) |
| **Mutable** | It can be changed with `add()`, `remove()` |
| **Fast lookup** | `x in s` is very fast, even with a million items |
| **Only immutable items** | Numbers, strings, tuples — yes; lists — no |

### Main methods

| Method | What it does | Example |
|---|---|---|
| `s.add(x)` | Adds an item | `colors.add("yellow")` |
| `s.remove(x)` | Removes it (`KeyError` if missing) | `colors.remove("red")` |
| `s.discard(x)` | Removes it (silently if missing) | `colors.discard("pink")` |
| `x in s` | Is it there? | `"blue" in colors` |
| `len(s)` | Number of items | `len(colors)` |

### Operations on sets

Two sets: `a = {1, 2, 3, 4}` and `b = {3, 4, 5}`.

| Operation | Symbol | Meaning | Result |
|---|---|---|---|
| Union | <code>a &#124; b</code> | every item from both | `{1, 2, 3, 4, 5}` |
| Intersection | `a & b` | in both | `{3, 4}` |
| Difference | `a - b` | in `a` but not in `b` | `{1, 2}` |
| Symmetric difference | `a ^ b` | in only one of them | `{1, 2, 5}` |
| Subset | `a <= b` | is all of `a` inside `b`? | `False` |

```mermaid
flowchart LR
    subgraph A["a = {1, 2, 3, 4}"]
        A1["1, 2 — only in a: a - b"]
        AB["3, 4 — in both: a & b"]
    end
    subgraph B["b = {3, 4, 5}"]
        B1["5 — only in b: b - a"]
    end
    AB --- B1
```

## Real-life example: two friends’ games

Mia and Leo wrote lists of their favourite computer games (and wrote some games twice). We will find:

- games they both like (to play together);
- games only Mia likes (to recommend to Leo);
- how many different games were mentioned in total.

## Flowchart

```mermaid
flowchart TD
    A(["Start"]) --> B["mia_list, leo_list — with duplicates"]
    B --> C["mia = set(mia_list), leo = set(leo_list)"]
    C --> D["both = mia & leo"]
    D --> E{"is both empty?"}
    E -- "Yes" --> F[/"No games in common"/]
    E -- "No" --> G[/"Play together: both"/]
    F --> H[/"Tip: mia - leo, total: len(mia | leo)"/]
    G --> H
    H --> Z(["End"])
```

## Code in three languages

:::tabs
```python-run
mia_list = ["Minecraft", "Chess", "Tetris", "Minecraft", "Football"]
leo_list = ["Chess", "Sudoku", "Minecraft", "Sudoku"]

mia = set(mia_list)
leo = set(leo_list)
print("Mia:", len(mia_list), "entries →", len(mia), "different games")

both = mia & leo
if both:
    print("Play together:", sorted(both))
else:
    print("No games in common")

print("Recommend to Leo:", sorted(mia - leo))
print("Recommend to Mia:", sorted(leo - mia))
print("Different games in total:", len(mia | leo))
print("Liked by only one:", sorted(mia ^ leo))

leo.add("Tetris")
print("Now together:", sorted(mia & leo))
```
```scratch
event: when ▶ clicked
variables: delete all of unique
variables: set i to `1`
control: repeat (length of records)
  control: if (not (unique contains (item i of records) ?)) then
    variables: add (item i of records) to unique
  variables: change i by `1`
looks: say (join `Different games: ` (length of unique))
```
```cpp
#include <iostream>
#include <set>
#include <string>
#include <algorithm>
#include <iterator>
using namespace std;

int main() {
    set<string> mia = {"Minecraft", "Chess", "Tetris", "Minecraft", "Football"};
    set<string> leo = {"Chess", "Sudoku", "Minecraft", "Sudoku"};
    cout << "Mia: " << mia.size() << " different games" << endl;   // 4

    set<string> both;
    set_intersection(mia.begin(), mia.end(), leo.begin(), leo.end(),
                     inserter(both, both.begin()));
    cout << "Play together: ";
    for (const string &game : both) cout << game << " ";
    cout << endl;

    cout << "Does Mia have Sudoku? " << (mia.count("Sudoku") ? "yes" : "no") << endl;
}
```
:::

:::note Sets in other languages
Scratch has no sets: before adding an item to a list, we check it with the `… contains …?` block and skip duplicates ourselves. C++ has `std::set` — it removes duplicates by itself and keeps items sorted; `set_intersection` and `set_union` are used for intersection and union.
:::

## Detailed explanation of the code

- `set(mia_list)` turns the list into a set; the second “Minecraft” disappears. That’s why 5 entries become 4 different games. This is the shortest way to remove duplicates.
- `mia & leo` — intersection: games that both of them have.
- `if both:` — an empty set counts as `False` and a non-empty one as `True`; there’s no need to write `len(both) > 0`.
- `sorted(both)` — a set is unordered, so for neat output we turn it into an alphabetical **list**.
- `mia - leo` and `leo - mia` — difference depends on the order: the results are different!
- `mia | leo` — union; `len()` gives the total number of different games.
- `mia ^ leo` — symmetric difference: games that only one of them likes.
- `leo.add("Tetris")` — a set is mutable, and after adding, the intersection changes too.

:::warning The empty set
`s = {}` is an empty **dictionary**, not a set! An empty set can only be created with `set()`. Also, indexes like `s[0]` don’t work on a set — if you need one, do `list(s)` or `sorted(s)` first.
:::

:::tip Which container when?
**List** — order matters and duplicates are allowed (a queue, marks). **Dictionary** — you need to find a value by name (a phone book). **Set** — only “is it there or not” and uniqueness matter (visitors, tags).
:::

## Practice exercises

1. **Unique words.** The user types a sentence. Collect its words (using `lower()` and `split()`) into a set and print how many **different** words there are, and the words themselves in alphabetical order.
2. **School clubs.** `chess = {"Mia", "Leo", "Zara", "Sam"}` and `football = {"Zara", "Ben", "Mia", "Ava"}`. Find who goes to both clubs; who goes only to chess; how many people go to at least one club; and who goes to exactly one club.
3. **Lottery check.** The winning numbers are `{7, 13, 21, 34, 42}`. The user enters 5 numbers. Use an intersection to find how many numbers matched and print them. If the user enters the same number twice, warn “numbers must not repeat” (hint: compare with `len(set(...))`).

:::quiz
? What is `len({1, 2, 2, 3, 3, 3})`?
- 6
+ 3
- 1
- An error
> A set doesn’t keep duplicates: only 1, 2, 3 remain.
? What does `{1, 2, 3} & {2, 3, 4}` return?
- `{1, 2, 3, 4}`
+ `{2, 3}`
- `{1, 4}`
- `{1}`
> `&` is the intersection: the items found in both sets.
? How do you create an empty set?
- `s = {}`
- `s = []`
+ `s = set()`
- `s = ()`
> `{}` creates an empty dictionary; only `set()` makes an empty set.
:::
