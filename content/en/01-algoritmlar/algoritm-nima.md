Every morning you do the same things: wake up, wash, have breakfast, go to school. If you mix them up — say, go to school first and wake up later — nothing works. So **order matters**. It is exactly the same for a computer.

## The idea of an algorithm

An **algorithm** is an **exact sequence of steps** that solves a problem or reaches a goal.

The word comes from the name of the great 9th-century scholar **Muhammad ibn Musa al-Khwarizmi**, who was born in Khorezm (in today’s Uzbekistan). When his works were translated into Latin, his name was written as *“Algoritmi”*. So a word programmers use every day comes from his name!

:::note Algorithms in everyday life
A recipe, instructions for charging a phone, your route home from school, column addition in maths — all of these are algorithms.
:::

The steps for making tea in the animation below are mixed up. Put them in the right order.

::: widget algorithm-order

## Properties of a good algorithm

Not every list of steps is a good algorithm. A correct algorithm has these properties:

| Property | Meaning | Example |
|---|---|---|
| **Precision** | Every step is understood the same way | Not “add some salt”, but “add 1 teaspoon of salt” |
| **Discreteness** | Split into separate steps | Step 1, step 2, step 3… |
| **Effectiveness** | It leads to a result | The tea is ready |
| **Finiteness** | The number of steps is not infinite | It finishes in 10 minutes, not a day |
| **Generality** | It works for similar problems | Adding any two numbers |

### Computers aren’t “smart”, but they are obedient

A computer follows commands **literally**. If you tell a robot to “go to the door” but there is a wall in front of it, it will bump into the wall — it cannot “think up” a way around. That is why you, the algorithm writer, must plan every step.

## From algorithm to program

A **program** is an algorithm written in a language the computer understands (a programming language). For example, “say hello three times” looks like this in different languages:

:::tabs
```scratch
event: when ▶ clicked
looks: say `Hello!` for `1` seconds
looks: say `Hello!` for `1` seconds
looks: say `Hello!` for `1` seconds
```
```python-run
print("Hello!")
print("Hello!")
print("Hello!")
```
```cpp
#include <iostream>
int main() {
    std::cout << "Hello!\n";
    std::cout << "Hello!\n";
    std::cout << "Hello!\n";
}
```
```javascript
console.log("Hello!");
console.log("Hello!");
console.log("Hello!");
```
:::

The idea is the same — only the writing rules (the syntax) differ. Change the Python code: add a fourth line.

## Controlling a robot

The best way to practise algorithmic thinking is to control a robot. Imagine a robot on a grid that knows only three commands:

- **Forward** — move one cell ahead;
- **Turn left** — turn 90° left on the spot;
- **Turn right** — turn 90° right on the spot.

The robot faces right, and the star is 2 cells to the right and 1 cell down. A correct algorithm: *Forward → Forward → Turn right → Forward*. Forget the turn and the robot ends up somewhere else.

:::tip Game
In the **“Robot path”** game at the end of this lesson you solve exactly these puzzles. The first levels are easy; the later ones are real brain-teasers!
:::

## Exercises

1. Write the algorithm of your route from school to home in at least 6 steps.
2. Which steps of “frying potatoes” cannot be swapped? Why?
3. Why isn’t “Tidy up the room nicely” an algorithm? Break it into precise steps.
4. Add two lines to the Python code to print your name and your grade.

:::quiz
? What is an algorithm?
- A part inside the computer
+ An exact sequence of steps that leads to a result
- The name of a programming language
- Only a maths formula
> An algorithm is a precise, ordered sequence of steps.
? Whose name does the word “algorithm” come from?
- Isaac Newton
- Avicenna
+ Muhammad al-Khwarizmi
- Ulugh Beg
> Al-Khwarizmi’s name was written in Latin as “Algoritmi”.
? Which sentence can be a step of an algorithm?
- Wait a little
+ Wait 3 minutes
- Think carefully
> Precision: a step must always be understood the same way.
:::
