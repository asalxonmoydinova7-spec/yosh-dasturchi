Congratulations — you’ve learned all the main ideas of programming! Now let’s combine them into a **real game**. The computer picks a number from 1 to 100 and you try to guess it. After each guess, the computer hints “higher” or “lower”.

## Play first

Before writing code, it helps to feel how the game works. Here is a ready-made version — play it, then press “🤖 Let the computer guess”.

::: widget guess-number

## Splitting the problem

Writing a big program all at once is hard. Following algorithmic thinking, we split it into small steps:

1. Pick a random number. → the `random` module
2. Ask the player for a guess. → `input()`, `int()` (chapter 2)
3. Compare the guess with the number. → `if / elif / else` (chapter 3)
4. Repeat until it is found. → `while` (chapter 4)
5. Count the tries. → a variable (chapter 2)

## Step 1: a random number

Python’s `random` module has functions for random numbers. Run this a few times — you get a different number each time:

```python-run
import random
number = random.randint(1, 100)
print("The computer picked:", number)
```

`import` loads a ready-made module into the program, and `randint(1, 100)` returns a random whole number from 1 to 100 (100 included).

## Steps 2–3: one guess

```python-run
import random
number = random.randint(1, 100)
guess = int(input("Enter a number from 1 to 100: "))
if guess < number:
    print("Go higher!")
elif guess > number:
    print("Go lower!")
else:
    print("You got it!")
print("The number was", number)
```

## Steps 4–5: the full game

Now we put everything inside a loop and count the tries:

:::tabs
```python-run
import random

number = random.randint(1, 100)
tries = 0
print("I picked a number from 1 to 100. Can you guess it?")

while True:
    guess = int(input("Your guess: "))
    tries += 1
    if guess < number:
        print(guess, "is too small. Higher!")
    elif guess > number:
        print(guess, "is too big. Lower!")
    else:
        print("🎉 You got it! The number was", number)
        print("Tries:", tries)
        break
```
```scratch
event: when ▶ clicked
variables: set number to (pick random `1` to `100`)
variables: set tries to `0`
control: repeat until answer = number
  sensing: ask `Your guess?` and wait
  variables: change tries by `1`
  control: if answer < number then
    looks: say `Higher!` for `1` seconds
  control: if answer > number then
    looks: say `Lower!` for `1` seconds
looks: say `You got it!`
```
```cpp
#include <iostream>
#include <cstdlib>
#include <ctime>
int main() {
    std::srand(std::time(nullptr));
    int number = std::rand() % 100 + 1, guess = 0, tries = 0;
    while (guess != number) {
        std::cout << "Your guess: ";
        std::cin >> guess;
        tries++;
        if (guess < number) std::cout << "Higher!\n";
        else if (guess > number) std::cout << "Lower!\n";
    }
    std::cout << "You got it! Tries: " << tries;
}
```
```javascript
const number = Math.floor(Math.random() * 100) + 1;
let tries = 0;
while (true) {
  const guess = Number(prompt("Your guess:"));
  tries++;
  if (guess < number) alert("Higher!");
  else if (guess > number) alert("Lower!");
  else { alert(`You got it! Tries: ${tries}`); break; }
}
```
:::

:::tip The fastest strategy
Always guess the **middle** of the remaining range: 50, then 25 or 75, and so on. Each guess halves the options, so you can find any number out of 100 in **at most 7 tries** (2⁷ = 128 > 100). This method is called **binary search** and is used in real programs — for example, to look up a word in a dictionary.
:::

## Improving the game

The basic game is ready. Develop it yourself:

| Improvement | Skills needed |
|---|---|
| Limit the tries to 7 | `if`, `break` |
| Difficulty: easy (1–10), medium (1–100), hard (1–1000) | `input()`, `if/elif` |
| If letters are typed, ask again instead of crashing | `str.isdigit()` |
| “Play again?” after the game | an outer `while` loop |
| Store every guess in a list and print it at the end | list, `append()` |
| Put the game in a function: `game(top)` | `def`, a parameter |

## Exercises

1. Limit the tries to 7. If they run out, print “You lose” and show the number.
2. At the end, rate the result: 1–5 tries — “Genius!”, 6–8 — “Good”, 9 or more — “Keep practising”.
3. Write the reverse game: you think of a number and the computer finds it with binary search.
4. Write “Rock, paper, scissors” (`random.choice(["rock", "paper", "scissors"])`).

:::quiz
? Which value can `random.randint(1, 6)` NOT return?
- 1
- 6
+ 7
- 3
> randint includes both ends: 1 to 6.
? Why is the game loop written with `while True`?
- So the loop runs once
+ The number of tries is unknown; we leave with break
- Because for can’t be used
? In binary search over 1–100, what is the first guess?
- 1
+ 50
- 100
- A random number
:::
