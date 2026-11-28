Look at a clock: when the minute hand makes one full turn, the hour hand moves one step. In other words, inside every hour, 60 minutes “tick by”. Programming works the same way: one loop can run **inside** another. This is called a **nested loop**. Times tables, chessboards, cinema seats — they are all drawn with nested loops.

## Theory

### How does a nested loop work?

```python
for i in range(3):        # outer loop
    for j in range(4):    # inner loop
        print(i, j)
```

The rule is simple: **on every step of the outer loop, the inner loop runs completely, from start to finish.** In the example above, the outer loop repeats 3 times and the inner loop repeats 4 times each time. So `print` runs **3 × 4 = 12** times in total.

| `i` (outer) | values of `j` (inner) |
|---|---|
| 0 | 0, 1, 2, 3 |
| 1 | 0, 1, 2, 3 |
| 2 | 0, 1, 2, 3 |

:::tip Think of a table
The outer loop is the **rows**, the inner loop is the **columns**. If you imagine `i` as the row number and `j` as the column number, a nested loop fills the table left to right, top to bottom.
:::

### `break` — stop the loop

The `break` command immediately ends **the nearest loop it is in**. The program moves on to the line after that loop. A `break` in the inner loop does not stop the outer loop!

### `continue` — go to the next step

`continue` skips the rest of the current step and moves to the **next step** of the loop. The loop does not stop.

| Command | What it does | Real-life comparison |
|---|---|---|
| `break` | Ends the loop completely | You found the book you wanted — you stop searching the shelf |
| `continue` | Skips only this step | You skip a song you don’t like and listen to the next one |

### `for … else`

In Python you can add `else` to a loop: it runs only if the loop reached the end **without a `break`**. This is very handy for the “not found” case.

## Real-life example: finding a free cinema seat

A cinema has 4 rows with 6 seats each. Some seats are taken. The cashier must find the **first free seat**: check row 1 from left to right, then row 2, and so on. As soon as a free seat is found, the search **stops** (`break`). Row 3 is under repair and is not checked at all (`continue`).

## Flowchart

```mermaid
flowchart TD
    A(["Start"]) --> B["row = 1"]
    B --> C{"row <= 4 ?"}
    C -- "No" --> N[/"No free seats"/]
    C -- "Yes" --> D{"row under repair?"}
    D -- "Yes: continue" --> M["row = row + 1"]
    D -- "No" --> E["seat = 1"]
    E --> F{"seat <= 6 ?"}
    F -- "No" --> M
    F -- "Yes" --> G{"seat free?"}
    G -- "Yes: break" --> H[/"Found: row, seat"/]
    G -- "No" --> I["seat = seat + 1"]
    I --> F
    M --> C
    H --> Z(["End"])
    N --> Z
```

## Code in three languages

First the classic example — a times table — and then the cinema:

:::tabs
```python-run
# 1) Times table (1–5)
for i in range(1, 6):
    for j in range(1, 6):
        print(f"{i * j:3}", end=" ")
    print()   # the row is finished — move to a new line

# 2) First free seat (0 — free, 1 — taken)
hall = [
    [1, 1, 1, 1, 1, 1],
    [1, 1, 1, 1, 1, 1],
    [0, 0, 0, 0, 0, 0],   # row 3 is under repair
    [1, 1, 0, 1, 0, 1],
]
repair = 3
found = False
for row in range(1, 5):
    if row == repair:
        continue
    for seat in range(1, 7):
        if hall[row - 1][seat - 1] == 0:
            print(f"Free seat: row {row}, seat {seat}")
            found = True
            break
    if found:
        break
else:
    print("No free seats")
```
```scratch
event: when ▶ clicked
variables: set i to `1`
control: repeat `5`
  variables: set j to `1`
  variables: set line to (empty)
  control: repeat `5`
    variables: set line to (join line (join (i * j) ` `))
    variables: change j by `1`
  looks: say line for `1` seconds
  variables: change i by `1`
```
```cpp
#include <iostream>
#include <iomanip>
using namespace std;

int main() {
    // Times table
    for (int i = 1; i <= 5; i++) {
        for (int j = 1; j <= 5; j++) {
            cout << setw(3) << i * j << " ";
        }
        cout << endl;
    }

    // Cinema: first free seat
    int hall[4][6] = {{1,1,1,1,1,1}, {1,1,1,1,1,1}, {0,0,0,0,0,0}, {1,1,0,1,0,1}};
    bool found = false;
    for (int row = 1; row <= 4 && !found; row++) {
        if (row == 3) continue;            // under repair
        for (int seat = 1; seat <= 6; seat++) {
            if (hall[row - 1][seat - 1] == 0) {
                cout << "Free seat: row " << row << ", seat " << seat << endl;
                found = true;
                break;                      // stops only the inner loop
            }
        }
    }
}
```
:::

:::note Scratch has no break
Scratch has no `break` block. Use the `repeat until …` block instead: `repeat until found = yes`. To stop the whole program, there is the `stop all` block.
:::

## Detailed explanation of the code

- `print(f"{i * j:3}", end=" ")` — `:3` pads the number to a width of 3 characters, so the columns line up. `end=" "` means “don’t move to a new line”.
- The empty `print()` after the inner loop moves to a new line when a row is finished. It sits **inside the outer** loop but **outside the inner** one (look at the indentation!).
- `hall` is a **list of lists** (a two-dimensional table). `hall[row - 1][seat - 1]` takes the row first, then the seat in that row. The `- 1` is needed because indexes start at 0 while people count from 1.
- `continue` — on row 3 the inner loop doesn’t run at all; we go straight to row 4.
- The inner `break` stops only the loop over seats. To stop the loop over rows too, we need the **flag** variable `found` and a second `break` in the outer loop.
- `for … else` — if the outer loop ends without a `break` (no seat found), the `else` part prints “No free seats”.

:::warning Watch the speed
Nested loops multiply the amount of work: 1000 × 1000 = **1,000,000** steps! Avoid heavy operations in the inner loop and cut unnecessary steps with `break` and `continue`.
:::

## Practice exercises

1. **Star triangle.** Read `n` and use a nested loop to draw a triangle with `n` rows: 1 `*` in row 1, 2 in row 2, and so on. Then draw it upside down (getting narrower towards the bottom).
2. **Prime numbers.** Print all prime numbers from 2 to 50. For each number, check divisors in an inner loop; `break` as soon as a divisor is found, and use `for … else` to print only the primes.
3. **Pairs.** In the list `[1, 2, 3, 4, 5]`, find all pairs that add up to `6` (`(1, 5)`, `(2, 4)`). So that no pair is printed twice and no number is paired with itself, start the inner loop at `range(i + 1, …)`.

:::quiz
? If `for i in range(3):` contains `for j in range(5):`, how many times in total does the inner loop body run?
- 5
- 8
+ 15
- 3
> On every step of the outer loop the inner loop runs completely: 3 × 5 = 15.
? What does a `break` inside the inner loop stop?
+ Only the inner loop
- Only the outer loop
- Both loops
- The whole program
> `break` ends only the nearest loop it is in; the outer loop carries on.
? What does `for x in range(5): if x == 2: continue; print(x)` print?
- 0 1
+ 0 1 3 4
- 2
- 0 1 2 3 4
> When `x == 2`, `continue` skips only that step, and the loop goes on with 3 and 4.
:::
