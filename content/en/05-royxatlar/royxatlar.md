If you need to store the marks of 30 students, will you create 30 variables: `mark1`, `mark2`, … `mark30`? That’s very clumsy. Instead, you can keep all the marks in one **list**.

## Creating a list

A **list** is a container that stores several values in order. It is written in square brackets `[ ]` with commas between items.

```python-run
fruits = ["apple", "pear", "grape"]
marks = [5, 4, 5, 3, 5]
mixed = ["Mia", 12, True, 1.55]
empty = []
print(fruits)
print(len(marks), "marks")
```

`len()` returns the number of items in a list.

## Indexes

Every item in a list has a position number — an **index**. The most important rule: **indexes start at 0**.

Experiment with the list in the animation: add items, remove them, sort them, and read values by index.

::: widget list-visual

```python-run
fruits = ["apple", "pear", "grape", "banana"]
print(fruits[0])    # first
print(fruits[2])    # third
print(fruits[-1])   # last
fruits[1] = "plum"  # change an item
print(fruits)
```

:::warning IndexError
A list of 4 items has indexes 0, 1, 2, 3. Asking for `fruits[4]` gives an `IndexError`.
:::

## List methods

| Method | What it does | Example |
|---|---|---|
| `append(x)` | Adds to the end | `fruits.append("plum")` |
| `insert(i, x)` | Inserts at position i | `fruits.insert(0, "quince")` |
| `pop()` | Removes and returns the last item | `last = fruits.pop()` |
| `remove(x)` | Removes the first x | `fruits.remove("pear")` |
| `sort()` | Sorts the list | `marks.sort()` |
| `reverse()` | Reverses the list | `marks.reverse()` |
| `x in list` | Is it there? (True/False) | `"apple" in fruits` |

## Lists and loops

Lists are especially powerful with loops. `for` takes each item in turn:

:::tabs
```python-run
marks = [5, 4, 5, 3, 5, 4]
total = 0
for mark in marks:
    total += mark
print("Average mark:", round(total / len(marks), 2))
print("Highest:", max(marks), "Lowest:", min(marks))
```
```scratch
event: when ▶ clicked
variables: delete all of marks
variables: add `5` to marks
variables: add `4` to marks
variables: set total to `0`
variables: set i to `1`
control: repeat length of marks
  variables: change total by (item i of marks)
  variables: change i by `1`
looks: say total / length of marks
```
```cpp
#include <iostream>
#include <vector>
int main() {
    std::vector<int> marks = {5, 4, 5, 3, 5, 4};
    int total = 0;
    for (int mark : marks) total += mark;
    std::cout << "Average: " << (double)total / marks.size();
}
```
```javascript
const marks = [5, 4, 5, 3, 5, 4];
let total = 0;
for (const mark of marks) total += mark;
console.log("Average:", total / marks.length);
```
:::

:::note Scratch counts from 1
In Scratch lists the first item is at position 1, while in Python, C++, and JavaScript it is at position 0. Keep this in mind when switching languages!
:::

## Slices

To take part of a list, write `[start:end]` (the end is not included):

```python-run
nums = [10, 20, 30, 40, 50, 60]
print(nums[1:4])   # [20, 30, 40]
print(nums[:3])    # the first three
print(nums[3:])    # from index 3 to the end
print(nums[::-1])  # reversed
```

## Exercises

1. Make a list of 5 friends’ names and print “Hello, …!” for each.
2. The user types 5 numbers — collect them in a list and find the largest and the average.
3. Copy only the even numbers from `[3, 8, 1, 9, 4]` into a new list.
4. Check with `in` whether `"apple"` is in the list and print a message.

:::quiz
? If `colors = ["red", "green", "blue"]`, what is `colors[1]`?
- red
+ green
- blue
- An error
> Indexes start at 0: 0 is red, 1 is green.
? Which method adds an item to the end of a list?
+ append()
- insert()
- add()
- push()
? What is `[5, 2, 8][-1]`?
- 5
- 2
+ 8
- An error
> Negative indexes count from the end: -1 is the last item.
:::
