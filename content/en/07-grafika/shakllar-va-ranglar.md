An artist first draws the outline of a shape in pencil, then fills it with paint and, if needed, makes the line thicker. The turtle can do exactly the same! In lesson 7.1 we drew a square and polygons with the turtle. Now we learn to draw **any polygon or circle**, **fill** shapes with colour, and control the **pen width**.

## Polygons and circles

### The regular polygon formula

To go all the way round a polygon and face its starting direction again, the turtle must turn a total of **360°**. So:

- in a shape with `n` corners, each **outside turn** = `360 / n` degrees;
- each **inside angle** = `180 − 360 / n` degrees.

| Shape | n | Turn `360/n` | Inside angle |
|---|---|---|---|
| Triangle | 3 | 120° | 60° |
| Square | 4 | 90° | 90° |
| Pentagon | 5 | 72° | 108° |
| Hexagon | 6 | 60° | 120° |
| Decagon | 10 | 36° | 144° |

Change the number of sides and watch the turtle:

::: widget polygon-turtle

### Circles and arcs: `circle()`

| Command | What it draws |
|---|---|
| `t.circle(50)` | A circle of radius 50 (on the turtle’s **left**) |
| `t.circle(-50)` | The same, but on the **right** |
| `t.circle(50, 180)` | A semicircle (a 180° arc) |
| `t.circle(50, steps=6)` | A hexagon drawn inside the circle |
| `t.dot(20, "red")` | A filled dot 20 pixels across |

:::note A circle is a polygon
A computer draws a circle as a polygon with lots of tiny sides. `circle(50, steps=6)` shows this clearly: the bigger `steps` is, the “rounder” the shape.
:::

## Filling shapes and pen width

### Colours

| Command | What it does |
|---|---|
| `t.pencolor("blue")` | Line (pen) colour |
| `t.fillcolor("yellow")` | Fill colour |
| `t.color("blue", "yellow")` | Both at once: pen, fill |
| `turtle.bgcolor("lightblue")` | Screen background colour |

Colours can be given by name (`"red"`, `"orange"`, `"purple"`), by HEX code (`"#4f46e5"`), or as RGB.

### Filling: `begin_fill()` / `end_fill()`

1. `t.begin_fill()` — “remember the shape drawn from here on”.
2. Draw the shape (it must be closed).
3. `t.end_fill()` — fills the shape with the `fillcolor`.

### Pen width and speed

| Command | What it does |
|---|---|
| `t.pensize(5)` | Line width of 5 pixels (default 1) |
| `t.speed(0)` | Fastest drawing (1 — slow, 10 — fast, 0 — instant) |
| `t.penup()` / `t.pendown()` | Move without drawing / draw again |
| `t.goto(x, y)` | Go to a coordinate |
| `t.hideturtle()` | Hide the turtle icon |

:::warning If the shape isn’t closed
`end_fill()` joins the start and end points with a straight line and fills what’s inside. If the shape isn’t closed, the filled area won’t look the way you expect.
:::

## Real-life example: a colourful house

Let’s draw a house like a child’s picture: a **yellow square** for the wall, a **red triangle** for the roof, a **blue square** for the window, and a **yellow sun** (a circle). Every part uses one all-purpose function — `polygon(n, length, colour)`.

## Flowchart

```mermaid
flowchart TD
    A(["polygon(n, length, colour)"]) --> B["fillcolor(colour), begin_fill()"]
    B --> C["i = 0"]
    C --> D{"i < n ?"}
    D -- "Yes" --> E["forward(length)"]
    E --> F["left(360 / n)"]
    F --> G["i = i + 1"]
    G --> D
    D -- "No" --> H["end_fill() — the shape is filled"]
    H --> Z(["End"])
```

## Code in three languages

:::tabs
```python
import turtle

t = turtle.Turtle()
t.speed(0)
t.pensize(3)
turtle.bgcolor("lightblue")

def polygon(n, length, colour):
    t.fillcolor(colour)
    t.begin_fill()
    for _ in range(n):
        t.forward(length)
        t.left(360 / n)
    t.end_fill()

def move_to(x, y):
    t.penup()
    t.goto(x, y)
    t.pendown()

move_to(-100, -100); polygon(4, 200, "gold")      # wall
move_to(-100, 100);  polygon(3, 200, "red")       # roof
move_to(-30, -20);   polygon(4, 60, "royalblue")  # window
move_to(180, 150)
t.color("orange", "yellow")
t.begin_fill(); t.circle(40); t.end_fill()        # sun

t.hideturtle()
turtle.done()
```
```scratch
event: when ▶ clicked
pen: erase all
pen: set pen size to `3`
pen: set pen color to `red`
motion: go to x: `-100` y: `100`
pen: pen down
control: repeat `3`
  motion: move `200` steps
  motion: turn ↺ (`360` / `3`) degrees
pen: pen up
pen: set pen color to `blue`
motion: go to x: `-30` y: `-20`
pen: pen down
control: repeat `4`
  motion: move `60` steps
  motion: turn ↺ `90` degrees
```
```cpp
#include <iostream>
#include <cmath>
using namespace std;

// The C++ standard library has no graphics (you need SFML, raylib, etc.).
// So we calculate the coordinates of the corners the turtle passes through.
void polygon(int n, double length) {
    double x = 0, y = 0, angle = 0;
    const double PI = acos(-1.0);
    cout << n << "-gon corners:" << endl;
    for (int i = 0; i < n; i++) {
        cout << "  (" << round(x) << ", " << round(y) << ")" << endl;
        x += length * cos(angle * PI / 180);
        y += length * sin(angle * PI / 180);
        angle += 360.0 / n;
    }
}

int main() {
    polygon(3, 200);
    polygon(4, 60);
}
```
:::

`turtle` doesn’t run in the browser (see lesson 7.1), but we can work out **where the turtle will go** right here:

```python-run
import math

def corners(n, length):
    x, y, angle = 0, 0, 0
    points = []
    for _ in range(n):
        points.append((round(x), round(y)))
        x += length * math.cos(math.radians(angle))
        y += length * math.sin(math.radians(angle))
        angle += 360 / n
    return points

for n in (3, 4, 6):
    print(f"{n} corners, turn {360 / n:.0f}°:", corners(n, 100))
```

:::note Scratch has no fill
Scratch’s **Pen** extension has colour, size, and lines, but no “fill shape” command. To make a filled shape, you draw many lines inside it with a thick pen, or use a ready-made costume (picture).
:::

## Detailed explanation of the code

- `polygon(n, length, colour)` puts chapter 6’s functions to work: one function draws the wall, roof, and window — only the arguments change.
- `t.fillcolor(colour)` and `begin_fill()` come **before** the loop and `end_fill()` **after** it — the fill happens once the shape is fully drawn.
- `left(360 / n)` is the regular polygon formula: 120° for a triangle, 90° for a square.
- `move_to(x, y)` is a helper: it lifts the pen, moves to the point, and puts the pen down again. Without it, stray lines would join the shapes.
- Two commands are written on one line with `;` — Python allows it, but use it only for short, related commands.
- `t.color("orange", "yellow")` — the sun has an orange outline and a yellow fill.
- In the calculation code, `math.cos` / `math.sin` work out in which direction and how far the turtle moves on each step — exactly the calculation done inside the turtle library.

## Practice exercises

1. **Traffic light.** Inside a black rectangle, draw three filled circles: red, yellow, and green. Place them one under another using `penup()`/`goto()`.
2. **Rainbow polygons.** Using `colours = ["red", "orange", "yellow", "green", "blue", "purple"]`, draw shapes from a triangle to an octagon, each in a different colour, increasing `pensize` by 1 each time.
3. **Moon and stars.** Using `circle(r, 180)` and `dot()`, draw a night sky: a dark blue background (`bgcolor`), a yellow crescent moon, and 20 white star dots in random places (with `random`).

:::quiz
? How many degrees must the turtle turn each time to draw a regular pentagon?
- 108°
+ 72°
- 60°
- 90°
> The outside turn is `360 / 5 = 72°`. 108° is the inside angle.
? In what order are the commands for filling a shape written?
+ `fillcolor` → `begin_fill()` → draw the shape → `end_fill()`
- draw the shape → `begin_fill()` → `end_fill()`
- `end_fill()` → draw the shape → `begin_fill()`
- `begin_fill()` → `end_fill()` → draw the shape
> `begin_fill()` starts “remembering” the shape, and `end_fill()` fills what was drawn.
? What does `t.pensize(10)` do?
- Makes the turtle 10 times bigger
+ Sets the line width to 10 pixels
- Moves 10 steps
- Sets the speed to 10
> `pensize` sets the width of the pen (line).
:::
