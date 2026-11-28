Cartoons are really a sequence of pictures that differ only slightly: when 24 pictures change every second, our eyes see **movement**. In computer games, the hero moves depending on **which key** you press. In this lesson we move the turtle around the coordinate plane to create **animation** and control it with the **keyboard** — in other words, we build our first simple game.

## Moving by coordinates

### The turtle screen is a coordinate plane

The turtle window is like the coordinate plane from maths class:

- the centre is the point `(0, 0)`, where the turtle starts;
- `x` grows to the right and shrinks to the left (becoming negative);
- `y` grows upwards and shrinks downwards.

| Command | What it does |
|---|---|
| `t.goto(x, y)` | Go to the point `(x, y)` in a straight line |
| `t.setx(x)` / `t.sety(y)` | Change only one coordinate |
| `t.xcor()` / `t.ycor()` | Get the current `x` / `y` |
| `t.setheading(90)` | Set the direction: 0 — right, 90 — up, 180 — left, 270 — down |
| `t.distance(x, y)` | Distance to a given point |

### How is animation made?

Animation is **small steps inside a loop**: on every step the object moves a little, the screen is refreshed, and there is a short pause.

1. `turtle.tracer(0)` — turn off automatic drawing (to avoid flicker).
2. In a loop: change the coordinate → `turtle.update()` — refresh the screen → `time.sleep(0.02)` — wait 20 ms.

**Velocity (dx, dy)** is how much `x` and `y` change on each step. When a ball hits a wall, the sign of its velocity flips (`dx = -dx`) — the ball “bounces”.

:::tip Frame rate
`time.sleep(0.02)` ≈ 50 frames per second. A short pause gives smooth, fast movement; a long one gives slow, “jumpy” movement.
:::

## Events when keys are pressed

### Event-driven programming

Until now our programs ran in order from top to bottom. In games, the program **waits for an event** (a key press, a mouse click) and, when it happens, calls the right function. Such a function is called an **event handler**.

| Command | What it does |
|---|---|
| `screen.listen()` | Start “listening” to the keyboard |
| `screen.onkey(func, "Up")` | Call `func()` when `↑` is released |
| `screen.onkeypress(func, "space")` | Call it when the space bar is pressed |
| `screen.onclick(func)` | Call `func(x, y)` on a mouse click |
| `screen.ontimer(func, 1000)` | Call `func()` after 1000 ms |

Key names: `"Up"`, `"Down"`, `"Left"`, `"Right"`, `"space"`, `"a"`, `"w"`, …

:::warning Don’t call the function — pass its name!
`screen.onkey(up, "Up")` is correct: you pass the function’s **name**, and turtle calls it later itself. `screen.onkey(up(), "Up")` is a bug: the function runs once immediately and its result (`None`) is passed.
:::

## Real-life example: the “Catch the apple” game

The turtle is a basket, controlled with the arrow keys. An **apple** (a red dot) appears at a random place on the screen. When the basket gets close to the apple (distance < 20), a **point** is scored and the apple moves to a new place. The basket must not leave the screen.

## Flowchart

```mermaid
flowchart TD
    A(["Start"]) --> B["screen, basket, apple, score = 0"]
    B --> C["listen(), onkey(...) — connect the arrows"]
    C --> D{"key pressed?"}
    D -- "No" --> D
    D -- "Yes" --> E["move the basket 20 steps"]
    E --> F{"outside the edge?"}
    F -- "Yes" --> G["bring it back to the edge"]
    F -- "No" --> H{"distance to apple < 20 ?"}
    G --> H
    H -- "Yes" --> I["score += 1, move the apple somewhere random"]
    H -- "No" --> D
    I --> D
```

## Code in three languages

:::tabs
```python
import turtle
import random

screen = turtle.Screen()
screen.title("Catch the apple")
screen.bgcolor("honeydew")

basket = turtle.Turtle("turtle")
basket.color("green")
basket.penup()

apple = turtle.Turtle("circle")
apple.color("red")
apple.penup()
apple.goto(100, 100)

label = turtle.Turtle()
label.hideturtle(); label.penup(); label.goto(-200, 200)
score = 0

def check():
    global score
    x = max(-220, min(220, basket.xcor()))   # keep it inside the edges
    y = max(-220, min(220, basket.ycor()))
    basket.goto(x, y)
    if basket.distance(apple) < 20:
        score += 1
        apple.goto(random.randint(-200, 200), random.randint(-200, 200))
        label.clear()
        label.write(f"Score: {score}", font=("Arial", 16, "bold"))

def up():
    basket.setheading(90);  basket.forward(20); check()
def down():
    basket.setheading(270); basket.forward(20); check()
def left():
    basket.setheading(180); basket.forward(20); check()
def right():
    basket.setheading(0);   basket.forward(20); check()

screen.listen()
screen.onkey(up, "Up")
screen.onkey(down, "Down")
screen.onkey(left, "Left")
screen.onkey(right, "Right")
turtle.done()
```
```scratch
event: when ▶ clicked
variables: set score to `0`
motion: go to x: `0` y: `0`
event: when [up arrow] key pressed
motion: change y by `20`
event: when [down arrow] key pressed
motion: change y by `-20`
event: when [right arrow] key pressed
motion: change x by `20`
control: if (touching Apple ?) then
  variables: change score by `1`
```
```cpp
#include <iostream>
#include <cmath>
#include <cstdlib>
using namespace std;

// Console version: move with w/a/s/d + Enter, q to quit.
int main() {
    int x = 0, y = 0, appleX = 40, appleY = 20, score = 0;
    char key;
    cout << "Basket (0,0). Apple (" << appleX << "," << appleY << ")" << endl;
    while (cin >> key && key != 'q') {
        if (key == 'w') y += 20;
        else if (key == 's') y -= 20;
        else if (key == 'a') x -= 20;
        else if (key == 'd') x += 20;
        if (hypot(x - appleX, y - appleY) < 20) {
            score++;
            appleX = (rand() % 11 - 5) * 20;
            appleY = (rand() % 11 - 5) * 20;
            cout << "Apple caught! Score: " << score << endl;
        }
        cout << "Basket (" << x << "," << y << "), apple (" << appleX << "," << appleY << ")" << endl;
    }
}
```
:::

The `turtle` window won’t open in the browser, but the “brain” of the animation — the coordinate and velocity maths — works here too. Here is a text animation of a ball bouncing off the walls:

```python-run
WIDTH, HEIGHT = 20, 6
x, y = 2, 1          # ball position
dx, dy = 1, 1        # velocity: movement per frame

for frame in range(1, 9):
    print(f"Frame {frame}: x={x}, y={y}")
    for row in range(HEIGHT):
        print("|" + "".join("●" if (col == x and row == y) else " " for col in range(WIDTH)) + "|")
    x += dx
    y += dy
    if x <= 0 or x >= WIDTH - 1:   # left/right wall
        dx = -dx
    if y <= 0 or y >= HEIGHT - 1:  # top/bottom wall
        dy = -dy
```

:::note Scratch — the master of events
Scratch is built entirely on events: the “when … key pressed” block in the yellow **Events** category is exactly Python’s `onkey()`. Movement uses `change x by …`, and collisions are checked with `touching …?`. The C++ standard library has no keyboard events — games use libraries such as SFML, SDL, or raylib; the console version above works through `cin`.
:::

## Detailed explanation of the code

- `turtle.Turtle("turtle")` and `turtle.Turtle("circle")` are two separate turtles: one is the basket, the other the apple. Each turtle is an object with its own position and colour.
- `penup()` — the basket and the apple must not leave trails as they move.
- `up()`, `down()`, … are **event handlers**. Each one sets the direction with `setheading`, moves 20 steps, and calls `check()`.
- `max(-220, min(220, basket.xcor()))` “clamps” a value into the range `[-220, 220]`: if the basket goes past the edge, it is put back on the edge.
- `basket.distance(apple) < 20` detects a **collision** using the distance between two objects.
- `global score` — `score` was created outside the function; to change it inside a function, you must declare it `global` (otherwise Python thinks it is a new local variable).
- `screen.listen()` + `onkey(...)` — the program now waits for keys. `turtle.done()` keeps the window open and goes on handling events.
- In the text animation, `dx = -dx` flips the direction at a wall; the ball physics in real games is based on exactly this idea.

## Practice exercises

1. **Drawing robot.** Make an arrow-controlled turtle, but with `pendown()` — it should leave a line where it goes. The `"space"` key lifts/lowers the pen, `"c"` clears the screen (`t.clear()`), and `"r"` changes to a random colour.
2. **Bouncing ball.** Using `tracer(0)`, `update()`, and `time.sleep()`, animate a ball bouncing off four walls. Each time it hits a wall, change its colour with `random.choice` and count the bounces.
3. **Improve “Catch the apple”.** Add a 30-second timer (`screen.ontimer`) and show the final score when time runs out. Bonus: every 5 points, make the apple smaller and the basket faster.

:::quiz
? Where does `t.goto(0, -100)` take the turtle?
- 100 steps right of the centre
- 100 steps above the centre
+ 100 steps below the centre
- The top-left corner
> `x = 0` is in line with the centre, and `y = -100` is below it.
? Why is there no `()` after `jump` in `screen.onkey(jump, "space")`?
+ The function’s name is passed, and turtle calls it when space is pressed
- Parentheses are optional
- Because `jump` is a variable
- It’s a mistake — parentheses are required
> If you write `jump()`, the function runs immediately and its result (`None`) is passed.
? What is done to the velocity `dx` when the ball hits the right wall?
- `dx = 0`
- `dx = dx + 1`
+ `dx = -dx`
- `dx = dy`
> Flipping the sign makes the ball move the opposite way — it “bounces”.
:::
