# Library Book Tracker in Python (Readowl)

A small desktop library app written in Python with Tkinter. Books live on three
shelves (Currently reading, Next up, Finished). You can move books between
shelves, add reading progress, search by title or author, and get a random
suggestion from the Next up shelf. A tree in the sidebar grows with every
finished book.

Final project for the course "Thinking in Algorithms and Complexity".

## How to run

1. Install Python 3 (Tkinter is included with the standard installer on Windows).
2. Download `library.py`.
3. Run it:

```
python library.py
```

When the program starts it runs its own tests and prints `All tests passed`
before the window opens.

## What is inside

| Part | Course topic |
| --- | --- |
| Small functions for drawing and for logic | Decomposition |
| Greeting by time of day, shelf rules | Variables, if / else |
| `page`, `mode`, `message` state | State and decisions |
| Loops over books, linear search | Loops and search |
| `new_progress`, `add_ten`, `assert` tests | Functions and testing |
| `.lower()`, slicing the color code, `in` | Strings |
| `books` list of lists, slices, tuple unpacking | Lists and tuples |
| `count_by_shelf()` | Dictionaries |
| `draw_branch()`, `count_branches()` | Recursion |

Author: Saparbek Matayev
