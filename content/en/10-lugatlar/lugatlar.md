Think of the contacts on your phone: you don’t memorise numbers — you search for “Mum” and the number appears. A dictionary book works the same way: you find a word and read its meaning. In Python, a link like “name → value” is stored in a **dictionary (dict)**. In a list you find an item by its **number** (index); in a dictionary you find it by its **key** (name).

## Theory

### Creating a dictionary

A dictionary is written in curly braces `{ }` as **`key: value`** pairs:

```python
phone = {"Mum": "07700 900123", "Dad": "07700 900456"}
student = {"name": "Mia", "age": 12, "class": "6B"}
empty = {}   # an empty dictionary
```

| Term | Meaning | In the example |
|---|---|---|
| **Key** | The “name” used to find a value | `"name"`, `"age"` |
| **Value** | The data linked to the key | `"Mia"`, `12` |
| **Item** | A key and its value together | `"name": "Mia"` |

### Dictionary rules

1. **Keys don’t repeat.** If you give the same key a value again, the old value is replaced.
2. **A key must be immutable**: a string, a number, `True/False`, or a tuple. A list cannot be a key.
3. **A value can be of any type**: a number, a string, a list, even another dictionary.
4. Since Python 3.7, a dictionary keeps items **in the order they were added**.

### Main operations

| Operation | What it does | Example |
|---|---|---|
| `d[key]` | Gets the value (`KeyError` if the key is missing) | `student["name"]` → `"Mia"` |
| `d.get(key, default)` | Gets the value, or `default` (or `None`) if missing | `student.get("height", 0)` → `0` |
| `d[key] = value` | Adds or changes | `student["age"] = 13` |
| `del d[key]` | Deletes the item | `del student["class"]` |
| `d.pop(key)` | Deletes and returns the value | `age = student.pop("age")` |
| `key in d` | Is the key there? | `"name" in student` → `True` |
| `len(d)` | Number of items | `len(student)` → `3` |
| `d.keys()` / `d.values()` / `d.items()` | Keys / values / pairs | `for k, v in d.items():` |

:::warning `in` checks only the keys
`"Mia" in student` is `False`, because `"Mia"` is a value, not a key. To check values: `"Mia" in student.values()`.
:::

## Real-life example: counting answers

A teacher asked the class “what’s your favourite fruit?” and wrote down the answers. We need to count how many times each fruit was named. A dictionary is perfect for this: **key — the fruit’s name, value — the count**. For each answer: if the fruit is already in the dictionary, add 1 to its count; if not, add it with the value 1.

## Flowchart

```mermaid
flowchart TD
    A(["Start"]) --> B["answers list, counts = {}"]
    B --> C{"another answer?"}
    C -- "No" --> G[/"print counts"/]
    C -- "Yes" --> D["fruit = next answer"]
    D --> E{"fruit in counts ?"}
    E -- "Yes" --> F["counts[fruit] += 1"]
    E -- "No" --> H["counts[fruit] = 1"]
    F --> C
    H --> C
    G --> Z(["End"])
```

## Code in three languages

:::tabs
```python-run
answers = ["apple", "banana", "apple", "grape", "banana", "apple", "mango"]

counts = {}
for fruit in answers:
    if fruit in counts:
        counts[fruit] += 1
    else:
        counts[fruit] = 1

print(counts)
for fruit, n in counts.items():
    print(f"{fruit:7} {'█' * n} {n}")

favourite = max(counts, key=counts.get)
print("Favourite fruit:", favourite)
print("Pears:", counts.get("pear", 0))
```
```scratch
event: when ▶ clicked
variables: delete all of fruits
variables: delete all of numbers
variables: set i to `1`
control: repeat (length of answers)
  variables: set fruit to (item i of answers)
  control: if (fruits contains fruit ?) then
    variables: set pos to (item # of fruit in fruits)
    variables: replace item pos of numbers with ((item pos of numbers) + `1`)
  control: else
    variables: add fruit to fruits
    variables: add `1` to numbers
  variables: change i by `1`
```
```cpp
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;

int main() {
    vector<string> answers = {"apple", "banana", "apple", "grape", "banana", "apple", "mango"};
    map<string, int> counts;       // key: string, value: int

    for (const string &fruit : answers) {
        counts[fruit]++;           // starts at 0 if missing
    }
    for (const auto &[fruit, n] : counts) {
        cout << fruit << ": " << n << endl;
    }
    cout << "Any pears? " << (counts.count("pear") ? "yes" : "no") << endl;
}
```
:::

:::note Scratch has no dictionaries
Scratch has no dictionary type, so we replace it with **two parallel lists**: `fruits` (the keys) and `numbers` (the values). Items in the same position form a pair. In C++, `std::map` plays the role of a dictionary (it keeps keys in alphabetical order).
:::

## Detailed explanation of the code

- `counts = {}` — an empty dictionary. Items are added to it during the loop.
- `if fruit in counts:` — has this fruit appeared before? `in` is very fast on a dictionary: however big the dictionary is, the check is almost instant (in a list, every item would have to be examined).
- `counts[fruit] += 1` takes the current value, adds 1, and writes it back. If the key were missing, this line would raise `KeyError` — that is why we checked with `in` first.
- `counts.items()` gives `(key, value)` pairs. `for fruit, n in …` unpacks them into two variables.
- `'█' * n` — multiplying a string by a number draws a simple “bar chart”.
- `max(counts, key=counts.get)` picks the key with the **largest value**.
- `counts.get("pear", 0)` — there is no pear, but instead of an error it returns `0`.

:::tip A shorter way
The whole `if/else` can be written in one line: `counts[fruit] = counts.get(fruit, 0) + 1`.
:::

### Nested dictionaries

A value can itself be a dictionary or a list — this is how complex data is stored:

```python-run
group = {
    "Mia": {"age": 12, "marks": [5, 4, 5]},
    "Leo": {"age": 11, "marks": [5, 5, 5]},
}
print(group["Leo"]["marks"][0])
for name, info in group.items():
    avg = sum(info["marks"]) / len(info["marks"])
    print(name, info["age"], "years old, average:", round(avg, 2))
```

## Practice exercises

1. **A mini translator.** Make a dictionary of 5 English words and their translations into another language you know. The user types a word; if there is a translation, print it, otherwise use `get()` to answer “That word isn’t in the dictionary”. Bonus: let the user add a new word.
2. **Letter frequency.** Count in a dictionary how many times each letter appears in a sentence the user types (ignore spaces), and find the most common letter.
3. **Shopping basket.** You are given `prices = {"bread": 2, "milk": 1, "apples": 3}` and `basket = {"bread": 2, "apples": 3}`. For each product in the basket, print `price × quantity` and work out the total. If the basket contains a product that has no price, print a warning.

:::quiz
? If `d = {"a": 1, "b": 2}`, what is `d["b"]`?
- `"b"`
+ `2`
- `1`
- `KeyError`
> You write the **key** inside the square brackets, and the value linked to it is returned.
? What does `d.get("y", 0)` return for `d = {"x": 5}`?
- `KeyError`
- `None`
+ `0`
- `5`
> When the key is not found, `get()` doesn’t raise an error — it returns the second argument (the default value).
? Which one **cannot** be a dictionary key?
- `"name"`
- `42`
+ `[1, 2]`
- `True`
> A key must be immutable. A list is mutable, so it can’t be a key (`TypeError`).
:::
