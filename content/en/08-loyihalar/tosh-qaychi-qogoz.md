“Rock, paper, scissors” is one of the best-known games in the world: rock blunts scissors, scissors cut paper, paper wraps rock. The rules are simple, but to turn the game into a program, **randomness** (`random`), **conditions**, a **dictionary**, a **loop**, and **functions** all have to work together. In this project we build a complete game against the computer, with a scoreboard.

## The computer’s choice (random)

### How does the computer “think”?

A computer doesn’t make decisions like a person. For a fair game, it must pick one of the three options **at random** — each with a probability of `1/3`. `random.choice()` from lesson 6.4 is perfect for this:

```python-run
import random

OPTIONS = ["rock", "scissors", "paper"]
for _ in range(5):
    print("The computer chose:", random.choice(OPTIONS))
```

### Checking the player’s choice

A person, on the other hand, can make typos: `"Rock"`, `" rock "`, `"r"`, or even `"tree"`. A “smart” game **cleans** the input (lesson 2.4) and understands short answers too:

| Typed | After cleaning | Result |
|---|---|---|
| `" Rock "` | `"rock"` | ✅ accepted |
| `"s"` | `"scissors"` (shortcut) | ✅ accepted |
| `"p"` | `"paper"` | ✅ accepted |
| `"tree"` | — | ❌ ask again |

:::note Pseudo-randomness and fairness
`random.choice` picks every option with the same probability. Over 300 games, the computer chooses rock, scissors, and paper about 100 times each. So in the long run nobody has an advantage — only people fall into “patterns” (for example, avoiding the same choice twice in a row).
:::

## Deciding the winner and keeping score

### Storing the rules in a dictionary

You could decide the winner with `if/elif`, but writing out all 9 cases (3 × 3) is long and error-prone. A smarter way is to store **who beats whom** in a dictionary:

```python
BEATS = {"rock": "scissors", "scissors": "paper", "paper": "rock"}
```

Now the rule fits in one line:

1. If the choices are the same — it’s a **draw**.
2. If `BEATS[player] == computer` — **the player wins**.
3. Otherwise — **the computer wins**.

### Keeping score

It’s handy to keep the score not in separate variables but **in a dictionary**: `score = {"player": 0, "computer": 0, "draw": 0}`. After each round, the winner’s value goes up by 1: `score[winner] += 1`.

:::tip A function should do one job
The `winner(player, computer)` function only **returns** the winner (`"player"`, `"computer"`, or `"draw"`) — it prints nothing and doesn’t change the score. That makes it easy to test on its own and reuse in other games.
:::

## Real-life example: a break-time tournament

At break time the class holds a “first to 3 wins” tournament: whoever wins 3 times first is the champion. Our program works the same way: the number of rounds isn’t known in advance, so we need a `while` loop, and the score is shown after every round.

## Flowchart

```mermaid
flowchart TD
    A(["Start"]) --> B["score = player:0, computer:0"]
    B --> C{"has anyone reached 3?"}
    C -- "Yes" --> M[/"Announce the tournament winner"/]
    C -- "No" --> D[/"input the player's choice"/]
    D --> E{"valid option?"}
    E -- "No" --> D
    E -- "Yes" --> F["computer = random.choice(OPTIONS)"]
    F --> G{"player == computer ?"}
    G -- "Yes" --> H["draw"]
    G -- "No" --> I{"BEATS[player] == computer ?"}
    I -- "Yes" --> J["score[player] += 1"]
    I -- "No" --> K["score[computer] += 1"]
    H --> L[/"round result and score"/]
    J --> L
    K --> L
    L --> C
    M --> Z(["End"])
```

## Code in three languages

:::tabs
```python-run
import random

OPTIONS = ["rock", "scissors", "paper"]
SHORT = {"r": "rock", "s": "scissors", "p": "paper"}
BEATS = {"rock": "scissors", "scissors": "paper", "paper": "rock"}
ICON = {"rock": "✊", "scissors": "✌️", "paper": "✋"}
TO_WIN = 3

def get_choice():
    while True:
        answer = input("Rock (r), scissors (s), or paper (p)? ").strip().lower()
        answer = SHORT.get(answer, answer)
        if answer in OPTIONS:
            return answer
        print("That's not an option, try again.")

def winner(player, computer):
    if player == computer:
        return "draw"
    if BEATS[player] == computer:
        return "player"
    return "computer"

score = {"player": 0, "computer": 0, "draw": 0}
rnd = 0
while score["player"] < TO_WIN and score["computer"] < TO_WIN:
    rnd += 1
    player = get_choice()
    computer = random.choice(OPTIONS)
    result = winner(player, computer)
    score[result] += 1
    message = {"player": "You win! 🎉", "computer": "The computer wins 🤖", "draw": "Draw 🤝"}[result]
    print(f"Round {rnd}: {ICON[player]} {player} vs {ICON[computer]} {computer} → {message}")
    print(f"   Score: you {score['player']} — {score['computer']} computer (draws: {score['draw']})")

print("🏆 Tournament winner:", "YOU!" if score["player"] == TO_WIN else "the computer")
```
```scratch
event: when ▶ clicked
variables: set player_score to `0`
variables: set comp_score to `0`
control: repeat until ((player_score) = `3`) or ((comp_score) = `3`)
  sensing: ask `rock, scissors, or paper?` and wait
  variables: set comp to (item (pick random `1` to `3`) of options)
  control: if ((answer) = (comp)) then
    looks: say `Draw!` for `1` seconds
  control: else
    control: if ((item (item # of (answer) in options) of beats) = (comp)) then
      variables: change player_score by `1`
    control: else
      variables: change comp_score by `1`
looks: say (join `Score: ` (join player_score (join ` : ` comp_score)))
```
```cpp
#include <iostream>
#include <string>
#include <map>
#include <random>
using namespace std;

string winner(const string &player, const string &comp, map<string, string> &beats) {
    if (player == comp) return "draw";
    if (beats[player] == comp) return "player";
    return "computer";
}

int main() {
    string options[3] = {"rock", "scissors", "paper"};
    map<string, string> beats = {{"rock", "scissors"}, {"scissors", "paper"}, {"paper", "rock"}};
    map<string, int> score = {{"player", 0}, {"computer", 0}, {"draw", 0}};
    mt19937 gen(random_device{}());
    uniform_int_distribution<int> pick(0, 2);

    string player;
    while (score["player"] < 3 && score["computer"] < 3 && cin >> player) {
        if (!beats.count(player)) { cout << "Invalid option" << endl; continue; }
        string comp = options[pick(gen)];
        string result = winner(player, comp, beats);
        score[result]++;
        cout << player << " vs " << comp << " -> " << result
             << " | " << score["player"] << ":" << score["computer"] << endl;
    }
}
```
:::

:::note In Scratch and C++
Scratch has no dictionaries, so we use two parallel lists: `options` = [rock, scissors, paper] and `beats` = [scissors, paper, rock] — items in the same position form a “who beats whom” pair (lesson 10.1). In C++, `std::map` plays the role of the dictionary and `mt19937` is the random number generator.
:::

## Detailed explanation of the code

- `OPTIONS`, `SHORT`, `BEATS`, and `ICON` separate the game’s **data** from its code. For example, to add “lizard” and “Spock”, you only need to extend these dictionaries.
- `get_choice()` keeps asking inside `while True` until a valid answer arrives, then returns it with `return`; `return` ends both the loop and the function.
- `SHORT.get(answer, answer)` turns `"r"` into `"rock"`, and if the key isn’t there, keeps the answer as it is (the default value of `get` from lesson 10.1).
- `winner()` covers three cases with three `return`s. It is a **pure function**: its result depends only on its arguments.
- `score[result] += 1` — the string returned by `winner()` is used directly as a dictionary key, so a point is added without any `if`.
- `{...}[result]` — building a dictionary and taking a value by key straight away: picking a message instead of writing a long `if/elif`.
- `while score["player"] < TO_WIN and score["computer"] < TO_WIN` — the loop goes on until someone reaches 3; draws don’t affect the score.

## Practice exercises

1. **Statistics.** At the end of the game, count in a dictionary how many times the player chose each option and find their “favourite” choice. Also work out the percentage of wins, losses, and draws.
2. **A smart computer.** Let the computer remember the player’s **previous** choice and, with a 50% chance, pick the option that beats it; otherwise it picks at random (`random.random() < 0.5`). Play 20 rounds and check whether the computer got stronger.
3. **Lizard and Spock.** Extend the game to 5 options: rock, paper, scissors, lizard, Spock. Now every option beats **two** others, so the values in `BEATS` become lists and the check becomes `computer in BEATS[player]`.

:::quiz
? Given `BEATS = {"rock": "scissors", "scissors": "paper", "paper": "rock"}`, who wins when the player picks “paper” and the computer picks “rock”?
+ The player
- The computer
- It’s a draw
- An error
> `BEATS["paper"] == "rock"` — paper beats rock.
? With what probability does `random.choice(["rock", "scissors", "paper"])` pick each option?
- Rock more often
+ Each with probability 1/3
- Always the first one
- Depending on the previous choice
> `choice` picks every item in the list with equal probability.
? Given `score = {"player": 2}`, what is `score["player"]` after `score["player"] += 1`?
- 2
+ 3
- 1
- `KeyError`
> The key exists, so its value goes up by 1: 2 + 1 = 3.
:::
