The board at a bus stop shows the next bus, and a music player quickly finds the last song in a playlist or “the first three”. All of this is **indexing**: reaching an item by its position (number). In this lesson we study every kind of index, **slicing**, and the most common mistakes in depth.

## Theory

### Positive and negative indexes

Every item has two “addresses”: a **positive** index counted from the start (from 0) and a **negative** index counted from the end (from −1).

| Item | `"A"` | `"B"` | `"C"` | `"D"` | `"E"` |
|---|---|---|---|---|---|
| Positive index | 0 | 1 | 2 | 3 | 4 |
| Negative index | −5 | −4 | −3 | −2 | −1 |

Formula: `a[-k]` is the same as `a[len(a) - k]`. The last item is always `a[-1]`, however long the list is.

:::warning IndexError
In a list of 5 items the allowed indexes are `0 … 4` and `−5 … −1`. `a[5]` or `a[-6]` gives **IndexError: list index out of range**. The most common cause is writing `a[len(a)]` (the right way is `a[len(a) - 1]` or `a[-1]`).
:::

### Changing an item by index

Lists are mutable, so you can replace a value by index: `a[2] = "Z"`. Swapping two items takes one line in Python: `a[0], a[-1] = a[-1], a[0]`.

### Slices: `a[start:stop:step]`

A slice makes a **new list** from part of the original.

| Part | Meaning | If left out |
|---|---|---|
| `start` | Index to begin at (included) | from the start |
| `stop` | Index to stop at (**not included**) | to the end |
| `step` | How many items to jump | 1 |

| Slice | Result for `a = ["A","B","C","D","E"]` |
|---|---|
| `a[1:4]` | `["B", "C", "D"]` |
| `a[:2]` | `["A", "B"]` — the first two |
| `a[-2:]` | `["D", "E"]` — the last two |
| `a[::2]` | `["A", "C", "E"]` — every other item |
| `a[::-1]` | `["E", "D", "C", "B", "A"]` — reversed |
| `a[:]` | a full copy |

:::tip Slices never raise an error
An index out of range raises an error, but a slice does not: `a[2:100]` simply returns the part up to the end, and `a[10:20]` returns an empty list `[]`.
:::

### Finding an index and `enumerate`

- `a.index(x)` returns the **first** index of the value `x` (`ValueError` if it is missing).
- `enumerate(a)` gives you each item together with its index in a loop: `for i, x in enumerate(a):`.

Experiment with indexes in the animation:

::: widget list-visual

## Real-life example: a music playlist

A playlist has 7 songs. The player must show the current song (by index), the next song (going back to the start after the last one), “the last 3 added”, and “reverse order”.

## Flowchart

```mermaid
flowchart TD
    A(["Start"]) --> B["playlist, current = 5"]
    B --> C[/"playlist[current] — now playing"/]
    C --> D["nxt = current + 1"]
    D --> E{"nxt == len(playlist) ?"}
    E -- "Yes" --> F["nxt = 0 — back to the start"]
    E -- "No" --> G[/"playlist[nxt] — next song"/]
    F --> G
    G --> H[/"playlist[-3:] — the last three"/]
    H --> Z(["End"])
```

## Code in three languages

:::tabs
```python-run
playlist = ["Star", "Spring", "River", "Wind", "Mountain", "Sky", "Sea"]
current = 5

print("Now:", playlist[current])
nxt = (current + 1) % len(playlist)   # after the last one — back to the first
print("Next:", playlist[nxt])
print("First:", playlist[0], "| Last:", playlist[-1])
print("Last three:", playlist[-3:])
print("Even positions:", playlist[::2])
print("Reversed:", playlist[::-1])
print("Index of 'River':", playlist.index("River"))

for number, title in enumerate(playlist, start=1):
    mark = "▶" if number - 1 == current else " "
    print(mark, number, title)
```
```scratch
event: when ▶ clicked
variables: delete all of playlist
variables: add `Star` to playlist
variables: add `Spring` to playlist
variables: add `River` to playlist
variables: set current to `3`
looks: say (join `Now: ` (item current of playlist)) for `2` seconds
variables: change current by `1`
control: if (current) > (length of playlist) then
  variables: set current to `1`
looks: say (join `Next: ` (item current of playlist))
```
```cpp
#include <iostream>
#include <vector>
#include <string>
using namespace std;

int main() {
    vector<string> playlist = {"Star", "Spring", "River", "Wind", "Mountain", "Sky", "Sea"};
    int current = 5;
    int n = playlist.size();

    cout << "Now: " << playlist[current] << endl;
    cout << "Next: " << playlist[(current + 1) % n] << endl;
    cout << "Last: " << playlist[n - 1] << endl;   // C++ has no -1 index!

    cout << "Last three: ";
    for (int i = n - 3; i < n; i++) cout << playlist[i] << " ";
    cout << endl << "Reversed: ";
    for (int i = n - 1; i >= 0; i--) cout << playlist[i] << " ";
    cout << endl;
}
```
:::

:::note Indexes across languages
In Python and C++ indexes start at **0**; in Scratch they start at **1**. Negative indexes and slices exist only in Python: in C++ you write `playlist[n - 1]` and use a loop instead of a slice. In C++, going out of range may not raise an error and instead return “garbage” — that is why `playlist.at(i)` is safer.
:::

## Detailed explanation of the code

- `(current + 1) % len(playlist)` — the `%` (remainder) operator “wraps” the index around: 6 + 1 = 7, 7 % 7 = 0 — after the last song we go back to the first. This trick is used all the time in circular queues (player turns, slideshows).
- `playlist[-3:]` means “from the third from the end to the end”. However long the playlist is, it always gives the last three.
- `playlist[::2]` — no start or stop, step 2: the items at indexes 0, 2, 4, 6.
- `playlist[::-1]` — a negative step walks from the end to the start. The original list doesn’t change (unlike `reverse()`).
- `enumerate(playlist, start=1)` gives a `(number, title)` pair on every step. `start=1` makes the numbering friendly for people, but the real index is still `number - 1`.
- `"▶" if … else " "` — a short condition (ternary expression): it puts a mark in front of the current song.

## Practice exercises

1. **Index detective.** For `a = [10, 20, 30, 40, 50, 60]`, first write the answer on paper, then check it with code: `a[2]`, `a[-2]`, `a[1:4]`, `a[:3]`, `a[3:]`, `a[::3]`, `a[-1:-4:-1]`. Which ones did you get wrong, and why?
2. **Circular queue.** A list holds the names of 4 players. Use `%` to print whose turn it is for each of 10 moves: `Move 1: Mia`, `Move 2: Leo`, … On move 5 it must be the first player again.
3. **Split a list and swap the halves.** Use slices to split a list of even length into two equal halves and swap them: `[1, 2, 3, 4, 5, 6]` → `[4, 5, 6, 1, 2, 3]`. Then swap the first and last items in a single line.

:::quiz
? If `a = [3, 6, 9, 12, 15]`, what is `a[-2]`?
- 6
+ 12
- 15
- IndexError
> −1 is the last item (15), −2 is the second from the end (12).
? What does `a[1:4]` return for `a = [0, 1, 2, 3, 4, 5]`?
- `[1, 2, 3, 4]`
+ `[1, 2, 3]`
- `[0, 1, 2, 3]`
- `[2, 3, 4]`
> The `stop` index is **not included** in the slice: indexes 1, 2, 3 are taken.
? Which access raises `IndexError` for a list of 4 items?
- `a[-4]`
- `a[3]`
+ `a[4]`
- `a[1:10]`
> The allowed indexes are 0…3 and −4…−1. A slice (`a[1:10]`) never raises an error, even past the end.
:::
