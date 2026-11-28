Look at the tile patterns on old mosques and palaces: the design is built from **one small motif repeated and rotated** many times. Nature works the same way: every part of a fern leaf looks like the whole leaf, and the branches of a snowflake have even smaller branches. Such “self-similar” shapes are called **fractals**. In this lesson we draw spiral patterns, stars, and fractals using loops, nested loops, and functions.

## Repeating spiral patterns

### The secret of a spiral: change a little each step

When drawing a square, the turtle moves the same distance every time. If we **increase the length a little** on every step, the line “unwinds” outwards — and we get a spiral:

```python
for i in range(100):
    t.forward(i * 2)   # the length grows by 2 each time
    t.left(90)         # a square spiral
```

Changing the turning angle gives different spirals:

| Turn | Result |
|---|---|
| `90°` | Square spiral |
| `120°` | Triangular spiral |
| `91°` or `89°` | A square spiral that slowly twists round |
| `144°` | Star-shaped spiral |
| `59°` | An almost hexagonal twisting spiral |

### Repeat a shape with a turn (a rosette)

The second method: draw one shape, turn the turtle a little, and draw it again. If the turns add up to 360°, you get a symmetrical flower: **36 times × 10° = 360°**.

```python
for i in range(36):
    for _ in range(4):        # inner loop — one square
        t.forward(100)
        t.left(90)
    t.left(10)                # outer loop — a small turn
```

:::tip Bring it to life with colour
If you pick a colour from `colours = ["red", "orange", "yellow", "green", "blue", "purple"]` with `t.pencolor(colours[i % 6])`, each step is drawn in a different colour — `%` wraps the list index around (remember lesson 5.3).
:::

## Stars and complex ornaments

### The star formula

To draw a five-pointed star, the turtle turns **144°**. Why? While drawing the star, the turtle makes **two** full turns: `5 × 144° = 720° = 2 × 360°`. The general rule: for a star with `n` points, the turn is `180 − 180 / n`.

| Points | Turn | Check |
|---|---|---|
| 5 | 144° | 5 × 144 = 720 |
| 7 | ≈154.3° | 7 × 154.3 ≈ 1080 |
| 9 | 160° | 9 × 160 = 1440 |

### A fractal: a function that calls itself

Fractals are drawn with **recursion** — a function calls **itself** inside its own body. For example, a tree: “draw a branch, and from its tip draw two **smaller trees**”. Each smaller tree is drawn by the same rule.

To stop recursion from going on forever, there must be a **stopping condition**: if the branch is too small (`length < 10`), the function returns without drawing anything.

:::warning Without a stopping condition
Without a stopping condition, a recursive function calls itself endlessly, and Python raises `RecursionError: maximum recursion depth exceeded`. Each recursive call must make the problem **smaller** (here, the branch length).
:::

## Real-life example: a greetings card

Let’s draw the decoration for a holiday card: a colourful **spiral flower** in the middle, **stars** in the corners, and a branching **fractal tree** at the bottom. Three separate functions — `flower()`, `star()`, and `tree()` — split the card into parts.

## Flowchart

How the fractal tree function works:

```mermaid
flowchart TD
    A(["tree(length)"]) --> B{"length < 10 ?"}
    B -- "Yes" --> Z(["return — stop"])
    B -- "No" --> C["forward(length) — branch"]
    C --> D["left(30)"]
    D --> E["tree(length * 0.7) — smaller left tree"]
    E --> F["right(60)"]
    F --> G["tree(length * 0.7) — smaller right tree"]
    G --> H["left(30), backward(length) — go back"]
    H --> Z2(["End"])
```

## Code in three languages

:::tabs
```python
import turtle

t = turtle.Turtle()
t.speed(0)
turtle.bgcolor("black")
colours = ["red", "orange", "yellow", "green", "cyan", "purple"]

def flower():
    for i in range(36):
        t.pencolor(colours[i % 6])
        for _ in range(4):
            t.forward(80)
            t.left(90)
        t.left(10)

def star(length, colour):
    t.color(colour, colour)
    t.begin_fill()
    for _ in range(5):
        t.forward(length)
        t.right(144)
    t.end_fill()

def tree(length):
    if length < 10:           # stopping condition
        return
    t.forward(length)
    t.left(30)
    tree(length * 0.7)        # recursion: left branch
    t.right(60)
    tree(length * 0.7)        # recursion: right branch
    t.left(30)
    t.backward(length)

flower()
t.penup(); t.goto(-250, 180); t.pendown(); star(60, "gold")
t.penup(); t.goto(0, -300); t.setheading(90); t.pendown()
t.pencolor("lime"); tree(90)
turtle.done()
```
```scratch
event: when ▶ clicked
pen: erase all
pen: pen down
variables: set length to `2`
control: repeat `100`
  pen: change pen color by `5`
  motion: move (length) steps
  motion: turn ↺ `91` degrees
  variables: change length by `2`
```
```cpp
#include <iostream>
#include <string>
using namespace std;

// Instead of graphics, we print the fractal tree's branches as text.
// Each call calls itself twice with a smaller length.
void tree(double length, int depth) {
    if (length < 10) return;                            // stopping condition
    cout << string(depth * 2, ' ') << "branch " << (int)length << endl;
    tree(length * 0.7, depth + 1);                      // left
    tree(length * 0.7, depth + 1);                      // right
}

int main() {
    // Sides of a square spiral: 2, 4, 6, ...
    for (int i = 1; i <= 10; i++) cout << i * 2 << " ";
    cout << endl;
    tree(40, 0);
}
```
:::

You can see a fractal even without the turtle — here is the Sierpiński triangle, drawn with nothing but loops and text:

```python-run
n = 16
for y in range(n - 1, -1, -1):
    line = " " * y
    for x in range(n - y):
        # if x and y share no 1 bits in binary — draw a triangle
        line += "▲ " if (x & y) == 0 else "  "
    print(line)

def branches(length):
    if length < 10:
        return 0
    return 1 + branches(length * 0.7) + branches(length * 0.7)

print("Branches in a tree of length 90:", branches(90))
```

:::note Recursion in Scratch
Recursion works in Scratch too: a block made in “My Blocks” can call itself. Ticking “run without screen refresh” when making the block speeds up the drawing. In the Scratch code, the `91°` turn slowly twists the spiral, and `change pen color by 5` changes the colour on every step.
:::

## Detailed explanation of the code

- `flower()` is a nested loop (lesson 4.3): the inner loop draws one square, and the outer loop repeats it 36 times, turning 10° each time.
- `colours[i % 6]` — `i` grows from 0 to 35, and `% 6` wraps it into 0–5, so the colours repeat in turn.
- `star()` — `right(144)` five times: the turtle turns round twice and draws a five-pointed star; `begin_fill`/`end_fill` fill it.
- `tree()` is a recursive function. `if length < 10: return` is the **stopping condition**. On every call the length is multiplied by `0.7`, so it shrinks, and the recursion is sure to end.
- `t.left(30)` → left tree → `t.right(60)` → right tree → `t.left(30)` — the turtle first turns 30° left, then 60° right (that is, 30° right of where it started), and at the end faces its original direction again.
- `t.backward(length)` — after drawing a tree, the turtle returns to the start of the branch. This matters: otherwise the next branch would start in the wrong place.
- The `branches()` function counts branches instead of drawing them — the results of the recursion are collected through `return` (lesson 6.3).

## Practice exercises

1. **Spiral lab.** Write `spiral(angle, steps)` and call it with angles of 90, 91, 120, 144, and 59 degrees. Colour each one with `colours[i % 6]` and note which angle gave the most beautiful pattern.
2. **Constellation.** Write `star(n, length)` with the general formula `180 − 180 / n` (`n` odd). Draw 5-, 7-, and 9-pointed stars side by side, filled with different colours.
3. **Koch snowflake.** Write a recursive `koch(length, level)`: if `level == 0`, `forward(length)`; otherwise split the line into 4 parts and, with turns `left(60)`, `right(120)`, `left(60)`, call itself 4 times with `length / 3`. Apply it to the 3 sides of a triangle to get a snowflake.

:::quiz
? What does `for i in range(36): square(); t.left(10)` draw?
- One big square
+ A flower of 36 squares rotated around the centre
- A spiral
- A 36-pointed star
> After each square there is a 10° turn: 36 × 10° = 360°, so you get a symmetrical flower.
? How many degrees must the turtle turn to draw a five-pointed star?
- 72°
- 108°
+ 144°
- 180°
> 5 × 144° = 720° — the turtle turns round twice and a star appears.
? Why does the recursive `tree()` function need the line `if length < 10: return`?
+ To stop the recursion
- To make the tree bigger
- To change the colour
- It has no effect
> Without a stopping condition the function calls itself forever and a `RecursionError` occurs.
:::
