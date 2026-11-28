Programming isn’t only numbers and text — you can draw beautiful pictures with code! Python’s **turtle** module is the easiest way. There is a turtle holding a pen on the screen: you give commands, it moves, and it leaves a line behind.

## The main commands

| Command | What it does |
|---|---|
| `forward(100)` | Move 100 steps forward |
| `backward(50)` | Move 50 steps back |
| `left(90)` | Turn 90° left |
| `right(45)` | Turn 45° right |
| `penup()` / `pendown()` | Lift / lower the pen |
| `color("red")` | Change the pen colour |
| `circle(50)` | Draw a circle with radius 50 |

## The first picture: a square

:::tabs
```python
import turtle
t = turtle.Turtle()

t.forward(100)
t.left(90)
t.forward(100)
t.left(90)
t.forward(100)
t.left(90)
t.forward(100)
t.left(90)

turtle.done()
```
```scratch
event: when ▶ clicked
pen: erase all
pen: pen down
motion: move `100` steps
motion: ↺ turn `90` degrees
motion: move `100` steps
motion: ↺ turn `90` degrees
motion: move `100` steps
motion: ↺ turn `90` degrees
motion: move `100` steps
```
:::

The same two lines repeat 4 times. What does that remind you of? Exactly — a **loop**!

```python
import turtle
t = turtle.Turtle()

for i in range(4):
    t.forward(100)
    t.left(90)

turtle.done()
```

:::note turtle doesn’t run in the browser
The `turtle` module opens its own window, so it can’t run on this page. Try it in Python on your computer (IDLE or VS Code), or use the animation below and the **“Turtle artist”** game — the same commands work there!
:::

## Regular polygons

For the turtle to draw a polygon and return to the start, it must turn a total of **360°**. So for an `n`-sided shape, every turn is `360 / n` degrees.

| Shape | Sides | Turn |
|---|---|---|
| Triangle | 3 | 120° |
| Square | 4 | 90° |
| Pentagon | 5 | 72° |
| Hexagon | 6 | 60° |
| Octagon | 8 | 45° |

Change the number of sides and watch the turtle draw:

::: widget polygon-turtle

The more sides there are, the closer the shape gets to a **circle**. In fact, `circle()` also draws a polygon with lots of sides!

## A universal drawing function

Using functions from chapter 6, let’s make a command that draws any polygon:

```python
import turtle
t = turtle.Turtle()

def polygon(n, length):
    for i in range(n):
        t.forward(length)
        t.left(360 / n)

polygon(3, 100)
polygon(6, 60)
polygon(10, 40)
turtle.done()
```

## Stars and patterns

To draw a star, the turtle turns 144° — it goes around the shape twice (5 × 144 = 720 = 2 × 360):

```python
for i in range(5):
    t.forward(150)
    t.right(144)
```

A loop inside a loop makes amazing patterns — for example, drawing 36 squares, turning 10° each time, makes a flower:

```python
for i in range(36):
    for j in range(4):
        t.forward(100)
        t.left(90)
    t.left(10)
```

:::tip Connection to geometry
Turtle graphics helps you understand angles, polygons, and symmetry from maths lessons in a “live” way. For example, you can check for yourself why a triangle’s angles add up to 180° while each outside turn is 120°.
:::

## Exercises

1. Draw an equilateral triangle (side 120).
2. Use `polygon` to draw shapes with 3 to 8 sides from the same point.
3. Use `color()` and `penup()`/`pendown()` to draw a traffic light (3 coloured circles).
4. Draw a spiral whose lines grow by 5 steps each time (`forward(i * 5)`).

:::quiz
? How many degrees does the turtle turn each time when drawing a hexagon?
- 90°
+ 60°
- 45°
- 120°
> 360 / 6 = 60.
? After `penup()`, what does `forward(50)` do?
- Draws a line
+ Moves 50 steps without drawing
- Nothing
? Which is the shortest code for a square?
+ A for loop that repeats forward and left 4 times
- 8 separate commands
- circle(4)
:::
