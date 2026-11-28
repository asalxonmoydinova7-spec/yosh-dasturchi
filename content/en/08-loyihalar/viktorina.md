At the end of every lesson in this book there is a “Check yourself” quiz: a question, options, the right answer, and an explanation. Now we build a **quiz app** like that ourselves! The app takes questions from a list, shuffles them, checks the answers, keeps score, and finally gives a **grade**. This is the book’s final project: lists, dictionaries, loops, conditions, functions, and `random` all work together in it.

## Working with a list of questions

### How should a question be stored?

Each question has several pieces of data: the text, the options, the right answer, and an explanation. We store them in one **dictionary**, and all the questions in a **list of dictionaries**:

```python
QUESTIONS = [
    {
        "question": "What number does a Python list index start at?",
        "options": ["0", "1", "-1", "10"],
        "answer": 0,                   # index of the right option
        "note": "Indexes start at 0.",
    },
    # ... more questions
]
```

| Structure | What it holds | Access |
|---|---|---|
| `QUESTIONS` | The list of all questions | `QUESTIONS[0]` — the first question |
| `QUESTIONS[0]` | One question’s dictionary | `QUESTIONS[0]["question"]` — its text |
| `QUESTIONS[0]["options"]` | The list of options | `QUESTIONS[0]["options"][1]` — the second option |

:::tip Keep data separate from code
If the questions are stored separately from the code, adding a question doesn’t require changing the program — you just append one more dictionary to the list. Big apps keep questions in a separate file (JSON) or a database.
:::

### Shuffling and showing the questions

- `random.shuffle(questions)` — the questions come in a different order every time (lesson 6.4). To avoid messing up the original list, we make a copy first: `questions = QUESTIONS.copy()` (lesson 5.2).
- `enumerate(options)` gives an index so the options can be shown with the letters `A`, `B`, `C`, `D`: `"ABCD"[i]`.
- The user types a letter: `"b"` → `.upper()` → `"B"` → `"ABCD".index("B")` → `1`.

## Final result and grading

At the end of the game we turn the result into a **percentage** and give a grade:

| Correct answers | Grade | Message |
|---|---|---|
| 90% and above | 5 | Excellent! You’re a real programmer! |
| 70–89% | 4 | Good! A little revision and you’re there |
| 50–69% | 3 | Satisfactory. Reread the topics you got wrong |
| below 50% | 2 | Go through the lessons once more |

We also keep a list of the **questions answered wrongly** and show it at the end with the right answers — the most useful part, because the student sees exactly what to revise.

:::warning Division when working out the percentage
`correct / total * 100` — in Python 3, `/` always gives a decimal result, so this works correctly. But if `total` is 0 (the question list is empty), you get a `ZeroDivisionError` — check for it in advance, as in lesson 8.2.
:::

## Real-life example: a programming quiz for the class

At the end of term, a teacher wants to run a revision quiz for Year 7 students. Each student opens the app on a computer, answers the questions, and at the end sees their grade and a list of mistakes. The order of the questions is different for everyone, so “copying” is hard.

## Flowchart

```mermaid
flowchart TD
    A(["Start"]) --> B["questions = copy of QUESTIONS, shuffle"]
    B --> C["correct = 0, mistakes = []"]
    C --> D{"another question?"}
    D -- "Yes" --> E[/"show the question and options A, B, C, D"/]
    E --> F[/"input the answer"/]
    F --> G{"valid letter?"}
    G -- "No" --> F
    G -- "Yes" --> H{"answer == right answer ?"}
    H -- "Yes" --> I["correct += 1"]
    H -- "No" --> J["mistakes.append(question)"]
    I --> D
    J --> D
    D -- "No" --> K["percent = correct / total * 100"]
    K --> L[/"show grade, percentage, and mistakes"/]
    L --> Z(["End"])
```

## Code in three languages

:::tabs
```python-run
import random

QUESTIONS = [
    {"question": "What number does a list index start at?", "options": ["1", "0", "-1", "10"],
     "answer": 1, "note": "In Python, indexes start at 0."},
    {"question": "Which keyword creates a function?", "options": ["func", "function", "def", "fn"],
     "answer": 2, "note": "def comes from the word define."},
    {"question": "What is len('hello')?", "options": ["4", "5", "6", "Error"],
     "answer": 1, "note": "The word ‘hello’ has 5 letters."},
    {"question": "How do you create an empty set?", "options": ["{}", "[]", "set()", "()"],
     "answer": 2, "note": "{} is an empty dictionary, set() is an empty set."},
    {"question": "Which number can random.randint(1, 3) NOT return?", "options": ["1", "2", "3", "4"],
     "answer": 3, "note": "randint(a, b) — from a to b, both ends included."},
]
LETTERS = "ABCD"

def grade(percent):
    if percent >= 90: return 5, "Excellent! You're a real programmer! 🏆"
    if percent >= 70: return 4, "Good! A little revision and you're there 👍"
    if percent >= 50: return 3, "Satisfactory. Reread the topics you got wrong 📖"
    return 2, "Go through the lessons once more 💪"

def get_answer():
    while True:
        letter = input("Your answer (A/B/C/D): ").strip().upper()
        if len(letter) == 1 and letter in LETTERS:
            return LETTERS.index(letter)
        print("Please type only A, B, C, or D.")

questions = QUESTIONS.copy()
random.shuffle(questions)
correct, mistakes = 0, []

for number, q in enumerate(questions, start=1):
    print(f"\n{number}/{len(questions)}. {q['question']}")
    for i, option in enumerate(q["options"]):
        print(f"   {LETTERS[i]}) {option}")
    if get_answer() == q["answer"]:
        correct += 1
        print("✅ Correct!")
    else:
        mistakes.append(q)
        print(f"❌ Wrong. The right answer: {LETTERS[q['answer']]}")

percent = correct / len(questions) * 100
mark, message = grade(percent)
print(f"\nResult: {correct}/{len(questions)} ({percent:.0f}%) — grade: {mark}. {message}")
for q in mistakes:
    print(f" • {q['question']} → {q['options'][q['answer']]} ({q['note']})")
```
```scratch
event: when ▶ clicked
variables: set correct to `0`
variables: set i to `1`
control: repeat (length of questions)
  sensing: ask (item i of questions) and wait
  control: if ((answer) = (item i of answers)) then
    variables: change correct by `1`
    looks: say `Correct!` for `1` seconds
  control: else
    looks: say (join `The right answer: ` (item i of answers)) for `2` seconds
  variables: change i by `1`
variables: set percent to (((correct) / (length of questions)) * `100`)
looks: say (join `Result: ` (join percent `%`))
```
```cpp
#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <random>
#include <cctype>
using namespace std;

struct Question {                  // a struct instead of a dictionary
    string text;
    vector<string> options;
    int answer;
};

int main() {
    vector<Question> questions = {
        {"List indexes start at?", {"1", "0", "-1", "10"}, 1},
        {"Which keyword creates a function?", {"func", "function", "def", "fn"}, 2},
        {"len(\"hello\") = ?", {"4", "5", "6", "Error"}, 1},
    };
    shuffle(questions.begin(), questions.end(), mt19937(random_device{}()));

    int correct = 0;
    for (const Question &q : questions) {
        cout << q.text << endl;
        for (int i = 0; i < 4; i++) cout << "  " << char('A' + i) << ") " << q.options[i] << endl;
        char letter;
        cin >> letter;
        if (toupper(letter) - 'A' == q.answer) { correct++; cout << "Correct!" << endl; }
        else cout << "Wrong. Answer: " << char('A' + q.answer) << endl;
    }
    double percent = 100.0 * correct / questions.size();
    cout << "Result: " << correct << "/" << questions.size() << " (" << percent << "%)" << endl;
}
```
:::

:::note Data structures in other languages
In Scratch, the questions and answers are kept in two parallel lists (`questions`, `answers`). In C++, a **struct** groups several fields of different types — a strictly typed relative of the Python dictionary.
:::

## Detailed explanation of the code

- `QUESTIONS` is a **list of dictionaries**. `q['question']`, `q['options']`, and `q['answer']` are the parts of one question. The right answer is stored not as text but as an **index** — that makes it easy to compare with a letter.
- `QUESTIONS.copy()` + `random.shuffle(questions)` — we shuffle the copy, so the original order is kept.
- `enumerate(questions, start=1)` gives the question number (`1/5`, `2/5`), and `enumerate(q["options"])` gives each option’s index; `LETTERS[i]` turns it into a letter.
- `get_answer()` keeps asking until a valid letter arrives and **returns** its index: `"C"` → `2`.
- `mistakes.append(q)` saves the whole question dictionary, so at the end we can show the question, the right answer, and the explanation.
- `grade(percent)` returns two values: the grade and a message (lesson 6.3). The conditions are checked from the highest percentage down — the order matters!
- `if percent >= 90: return 5, "..."` — a short one-line `if`: allowed when the body is a single line.

## Practice exercises

1. **Your own quiz.** Write at least 8 questions about a favourite subject (history, geography, biology) and add them to the app. Each time, pick only 5 of them at random (`random.sample`).
2. **Shuffle the options.** Shuffle each question’s **options** as well as the questions. This changes the index of the right answer — think about how to find it again (hint: remember the **text** of the right answer and look it up in the shuffled list with `.index()`).
3. **Time and high score.** Use `time.time()` to measure how long each answer takes; give 2 points for a correct answer in under 10 seconds and 1 point for a slower correct answer. At the end, show the best result so far (the high score) and congratulate the player on a new record.

:::quiz
? Given `q = {"question": "2+2?", "options": ["3", "4", "5"], "answer": 1}`, how do you get the text of the right answer?
- `q["answer"]`
+ `q["options"][q["answer"]]`
- `q["options"][1][1]`
- `q[1]`
> First `q["answer"]` gives the index (`1`), then the option at that index is taken: `"4"`.
? Why is `QUESTIONS.copy()` made first, instead of `random.shuffle(QUESTIONS)`?
+ So the original question list keeps its order
- `shuffle` only works on a copy
- To increase the number of questions
- To make it faster
> `shuffle` changes a list in place; with a copy, the original list stays as it was.
? 4 out of 5 questions were answered correctly. What grade does the table give?
- 5
+ 4
- 3
- 2
> 4 / 5 × 100 = 80% — that’s in the 70–89% band, so the grade is 4.
:::
