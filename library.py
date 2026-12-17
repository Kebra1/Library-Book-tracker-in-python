import math
import random
import tkinter as tk
from datetime import datetime

# ---------- DATA ----------
# Each book: [title, author, cover color, shelf, reading progress in %]
books = [
    ["Alpine Winter", "J. Brandt", "#7A9CC6", "Currently reading", 35],
    ["Blue Patterns", "A. Moreau", "#3D6CB9", "Currently reading", 60],
    ["Strategic Writing for UX", "T. Hall", "#F2F2F2", "Currently reading", 10],
    ["Eagles of the North", "L. Vitkus", "#8FA9C9", "Next up", 0],
    ["The Lord of the Rings", "J.R.R. Tolkien", "#1E1E1E", "Next up", 0],
    ["Rides Around the World", "M. Green", "#4C9A8B", "Next up", 0],
    ["Garden of Tales", "S. Ortiz", "#C9A74B", "Next up", 0],
    ["1984", "G. Orwell", "#9A9A9A", "Next up", 0],
    ["The Design of Everyday Things", "D. Norman", "#E8C23A", "Next up", 0],
    ["Steve Jobs", "W. Isaacson", "#EDEDED", "Finished", 100],
    ["Hands Together", "R. Cole", "#D96B6B", "Finished", 100],
    ["One Year Abroad", "K. Lind", "#3E8FA3", "Finished", 100],
    ["101 Swiss Trips", "P. Weber", "#4A90C2", "Finished", 100],
    ["The Hobbit", "J.R.R. Tolkien", "#5E7F5A", "Finished", 100],
    ["Logo Design Love", "D. Airey", "#111111", "Finished", 100],
]

SHELVES = ["Currently reading", "Next up", "Finished"]

# ---------- WINDOW ----------
W, H = 1000, 720
BROWN, BEIGE, PLANK = "#8B5A2B", "#F6EFE6", "#E3D5BD"

root = tk.Tk()
root.title("Readowl")
root.resizable(False, False)
c = tk.Canvas(root, width=W, height=H, bg="#E9EDF5", highlightthickness=0)
c.pack()

page = "home"             # "home" or "library"
mode = "shelves"          # inside the library: "shelves" or "all"
search = tk.StringVar()
message = ""              # little status line, e.g. "Moved 'X' to Finished"
suggestion = None         # the book picked by the "Surprise me" button


# ---------- SMALL HELPER FUNCTIONS ----------
def box(x1, y1, x2, y2, color, r=16):
    """Rounded rectangle."""
    p = [x1+r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y2-r, x2, y2,
         x2-r, y2, x1+r, y2, x1, y2, x1, y2-r, x1, y1+r, x1, y1]
    return c.create_polygon(p, smooth=True, fill=color, outline="", tags="ui")


def text(x, y, s, size=11, bold=False, color=BROWN, anchor="w", width=0):
    style = "bold" if bold else "normal"
    return c.create_text(x, y, text=s, anchor=anchor, fill=color, width=width,
                         font=("Georgia", size, style), tags="ui")


def button(x1, y1, x2, y2, label, command, color=BROWN, fg="white"):
    """A clickable rounded button."""
    b = box(x1, y1, x2, y2, color, 10)
    t = text((x1+x2)/2, (y1+y2)/2, label, 10, True, fg, "center")
    for item in (b, t):
        c.tag_bind(item, "<Button-1>", lambda e: command())


def shade(color, f):
    """Make a hex color darker (f < 1) or lighter (f > 1)."""
    r, g, b = [int(color[i:i+2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(min(255, int(v * f)) for v in (r, g, b))


def draw_cover(x, y, book, w=80, h=120):
    tags = ("ui", "b_" + book[0])                      # makes the whole cover clickable
    light = book[2] in ("#F2F2F2", "#EDEDED", "#E8C23A")
    ink = "#222222" if light else "white"              # text color

    c.create_rectangle(x+3, y+3, x+w+3, y+h+3, fill="#CFC2AE", outline="", tags="ui")  # shadow
    c.create_rectangle(x, y, x+w, y+h, fill=book[2], outline="", tags=tags)             # cover
    c.create_rectangle(x, y, x+7, y+h, fill=shade(book[2], 0.75), outline="", tags=tags)  # spine
    c.create_rectangle(x+11, y+7, x+w-5, y+h-7, outline=shade(book[2], 0.8 if light else 1.35),
                       tags=tags)                                                        # frame
    c.create_oval(x+w/2+3-3, y+15, x+w/2+3+3, y+21, outline=ink, tags=tags)             # ornament
    c.create_text(x+w/2+3, y+h/2, text=book[0], width=w-20, justify="center", fill=ink,
                  font=("Georgia", 7, "bold"), tags=tags)                               # title
    c.create_text(x+w/2+3, y+h-14, text=book[1], width=w-20, fill=ink,
                  font=("Georgia", 6, "italic"), tags=tags)                             # author
    c.tag_bind(tags[1], "<Button-1>", lambda e: open_details(book))


# ---------- LOGIC FUNCTIONS (no drawing, so they are easy to test) ----------
def new_progress(shelf, progress):
    """Week 5: a function that RETURNS a value. Progress after moving to a shelf."""
    if shelf == "Finished":
        return 100
    if shelf == "Next up":
        return 0
    if progress == 100:           # reading a finished book again starts from 0
        return 0
    return progress


def add_ten(progress):
    """Add 10%, but never go above 100."""
    return min(100, progress + 10)


def count_by_shelf():
    """Week 8: a dictionary  {shelf name: number of books}."""
    counts = {}
    for b in books:
        counts[b[3]] = counts.get(b[3], 0) + 1
    return counts


def count_branches(depth):
    """Week 9: recursion. A tree of this depth has 2**depth - 1 branches."""
    if depth == 0:                # base case
        return 0
    return 1 + 2 * count_branches(depth - 1)


def run_tests():
    """Week 5: assert tests. The program stops with an error if one is wrong."""
    assert new_progress("Finished", 35) == 100
    assert new_progress("Next up", 60) == 0
    assert new_progress("Currently reading", 100) == 0     # boundary: finished -> re-read
    assert new_progress("Currently reading", 35) == 35
    assert add_ten(0) == 10
    assert add_ten(90) == 100                              # boundary: exactly 100
    assert add_ten(100) == 100                             # boundary: never above 100
    assert sum(count_by_shelf().values()) == len(books)
    assert count_by_shelf()["Finished"] == 6
    assert count_branches(0) == 0
    assert count_branches(3) == 7
    print("All tests passed")


# ---------- WHAT THE BUTTONS DO ----------
def put_on_shelf(book, shelf):
    """Move a book to another shelf, fix its progress and say what happened."""
    global message
    book[3] = shelf
    book[4] = new_progress(shelf, book[4])
    message = "Moved '" + book[0] + "' to " + shelf
    draw()


def read_more(book):
    """Add 10% progress. At 100% the book is finished automatically."""
    book[4] = add_ten(book[4])
    if book[4] == 100:
        put_on_shelf(book, "Finished")
    else:
        draw()


def surprise():
    """Pick a random book from the Next up shelf."""
    global suggestion, message
    options = [b for b in books if b[3] == "Next up" and b is not suggestion]
    if not options:
        options = [b for b in books if b[3] == "Next up"]
    if options:
        suggestion = random.choice(options)
        message = ""
    else:
        suggestion = None
        message = "Your Next up shelf is empty."
    draw()


def start_suggestion():
    global suggestion
    book = suggestion
    suggestion = None
    put_on_shelf(book, "Currently reading")


def set_page(p):
    global page, message
    page = p
    message = ""
    draw()


def set_mode(m):
    global mode
    mode = m
    draw()


def move_to(book, shelf, win):
    win.destroy()
    put_on_shelf(book, shelf)


def open_details(book):
    """Small window with the book info and buttons that make sense for its shelf."""
    win = tk.Toplevel(root)
    win.title(book[0])
    win.geometry("320x270")
    win.configure(bg=BEIGE)
    win.transient(root)

    tk.Label(win, text=book[0], font=("Georgia", 14, "bold"), bg=BEIGE,
             fg=BROWN, wraplength=280).pack(pady=(20, 2))
    tk.Label(win, text="by " + book[1], font=("Georgia", 10), bg=BEIGE).pack()
    tk.Label(win, text="Now on shelf: " + book[3], font=("Georgia", 10, "bold"),
             bg=BEIGE, fg="#555").pack(pady=10)

    # only show the actions that make sense for this shelf
    if book[3] != "Currently reading":
        tk.Button(win, text="Start reading", width=24,
                  command=lambda: move_to(book, "Currently reading", win)).pack(pady=3)
    if book[3] != "Finished":
        tk.Button(win, text="Mark as finished", width=24,
                  command=lambda: move_to(book, "Finished", win)).pack(pady=3)
    if book[3] != "Next up":
        tk.Button(win, text="Put back in Next up", width=24,
                  command=lambda: move_to(book, "Next up", win)).pack(pady=3)
    tk.Button(win, text="Close", width=24, command=win.destroy).pack(pady=(10, 0))


# ---------- DRAWING: SIDEBAR ----------
def draw_branch(x, y, length, angle, depth):
    """Week 9: recursion. A branch draws two smaller branches, until depth is 0."""
    if depth == 0:                # base case: stop
        return
    x2 = x + length * math.sin(math.radians(angle))
    y2 = y - length * math.cos(math.radians(angle))
    c.create_line(x, y, x2, y2, fill=BROWN if depth > 2 else "#6B9A5B",
                  width=depth, tags="ui")
    draw_branch(x2, y2, length * 0.72, angle - 22, depth - 1)   # left branch
    draw_branch(x2, y2, length * 0.72, angle + 22, depth - 1)   # right branch


def draw_sidebar():
    text(115, 70, "Readowl", 18, True, anchor="center")
    c.create_line(190, 40, 190, H-40, dash=(3, 4), fill="#D8CDBB", tags="ui")

    # menu: Home and My library (click to switch page)
    for i, (name, key) in enumerate([("Home", "home"), ("My library", "library")]):
        y = 150 + i * 45
        active = (page == key)
        b = box(45, y-17, 178, y+17, "#EFE3D2" if active else "white", 10)
        t = text(70, y, name, 11, active)
        for item in (b, t):
            c.tag_bind(item, "<Button-1>", lambda e, k=key: set_page(k))

    # reading tree: grows by one level for every finished book
    done = count_by_shelf().get("Finished", 0)
    draw_branch(115, 438, 36, 0, min(8, done + 1))
    text(115, 450, str(done) + " books finished", 8, anchor="center")

    # "Continue reading" card
    box(55, 466, 175, 644, "#E9E2D8", 12)
    text(115, 482, "Continue reading", 8, anchor="center")
    reading = [b for b in books if b[3] == "Currently reading"]
    if reading:
        draw_cover(75, 494, reading[0])
        c.create_rectangle(75, 625, 155, 629, fill="#D8CDBB", outline="", tags="ui")
        c.create_rectangle(75, 625, 75 + 80 * reading[0][4] / 100, 629,
                           fill=BROWN, outline="", tags="ui")

    # user
    box(52, 650, 178, 685, "#EFE9E0", 10)
    c.create_oval(60, 656, 80, 676, fill="#555", outline="", tags="ui")
    text(90, 667, "Saparbek", 10, True, "#333")
    text(165, 667, ">", 10, True, "#333", anchor="center")


# ---------- DRAWING: HOME PAGE ----------
def draw_home():
    hour = datetime.now().hour
    greeting = "Good morning" if hour < 12 else "Good afternoon" if hour < 18 else "Good evening"
    text(230, 85, greeting + ", Saparbek", 20, True)
    text(230, 115, "Here is what is on your shelves today.", 10, color="#A89880")

    # three counters (click one to open the library)
    counts = count_by_shelf()                       # Week 8: dictionary
    for i, name in enumerate(SHELVES):
        x = 230 + i * 245
        count = counts.get(name, 0)
        card = box(x, 140, x+225, 215, "#EFE5D6", 14)
        n = text(x+20, 177, str(count), 26, True)
        label = text(x+65, 177, name, 11)
        for item in (card, n, label):
            c.tag_bind(item, "<Button-1>", lambda e: set_page("library"))

    # continue reading
    box(230, 235, 945, 445, "#EFE5D6", 14)
    text(255, 258, "Continue reading", 12, True)
    reading = [b for b in books if b[3] == "Currently reading"]
    if reading:
        b = reading[0]
        draw_cover(255, 282, b)
        text(365, 305, b[0], 15, True, width=560)
        text(365, 330, "by " + b[1], 10, color="#555")
        c.create_rectangle(365, 355, 745, 365, fill="#D8CDBB", outline="", tags="ui")
        c.create_rectangle(365, 355, 365 + 380 * b[4] / 100, 365, fill=BROWN,
                           outline="", tags="ui")
        text(760, 360, str(b[4]) + "%", 10, True)
        button(365, 385, 525, 420, "Read 10% more", lambda: read_more(b))
        button(540, 385, 720, 420, "Mark as finished",
               lambda: put_on_shelf(b, "Finished"), "#E3D5BD", BROWN)
    else:
        text(255, 330, "Nothing in progress right now. Pick a book below!", 11)

    # what to read next
    box(230, 465, 945, 640, "#EFE5D6", 14)
    text(255, 488, "What should I read next?", 12, True)
    if suggestion:
        draw_cover(255, 508, suggestion, 70, 105)
        text(350, 530, "How about " + suggestion[0] + "?", 13, True, width=560)
        text(350, 556, "by " + suggestion[1], 10, color="#555")
        button(350, 585, 510, 620, "Start reading", start_suggestion)
        button(525, 585, 685, 620, "Another one", surprise, "#E3D5BD", BROWN)
    else:
        text(255, 530, "Not sure what to pick? I can choose a book from Next up for you.",
             10, width=650)
        button(255, 565, 435, 603, "Surprise me", surprise)


# ---------- DRAWING: LIBRARY PAGE ----------
def draw_top():
    # tabs
    box(205, 52, 400, 90, "#EDE3D3", 14)
    on, off = "white", "#EDE3D3"
    tab1 = box(210, 57, 285, 85, on if mode == "shelves" else off, 10)
    tab2 = box(290, 57, 395, 85, on if mode == "all" else off, 10)
    t1 = text(247, 71, "Shelves", 9, True, anchor="center")
    t2 = text(342, 71, "All Books", 9, True, anchor="center")
    for item in (tab1, t1):
        c.tag_bind(item, "<Button-1>", lambda e: set_mode("shelves"))
    for item in (tab2, t2):
        c.tag_bind(item, "<Button-1>", lambda e: set_mode("all"))
    # search bar background (the Entry sits on top of it)
    box(410, 52, 945, 90, "#E4E1DC", 14)
    c.create_oval(424, 63, 436, 75, outline="#888", width=2, tags="ui")      # magnifier
    c.create_line(435, 74, 441, 80, fill="#888", width=2, tags="ui")


def draw_shelf(y, label, items):
    if label:
        text(215, y, label, 11, anchor="w")
    top = y + 25
    if not items:
        text(215, top + 50, "Nothing here yet", 10, color="#A89880")
    for i, b in enumerate(items[:6]):
        draw_cover(215 + i * 120, top, b)
    c.create_rectangle(205, top+120, 950, top+132, fill=PLANK, outline="", tags="ui")
    c.create_rectangle(205, top+132, 950, top+136, fill="#D6C7AA", outline="", tags="ui")


def draw():
    global suggestion
    c.delete("ui")
    box(20, 20, W-20, H-20, "white", 24)        # app frame
    draw_sidebar()
    box(200, 40, W-30, H-40, BEIGE, 22)         # main panel

    if suggestion and suggestion[3] != "Next up":   # it was moved somewhere else
        suggestion = None

    if page == "home":
        c.itemconfigure("entry", state="hidden")    # no search bar on Home
        draw_home()
    else:
        c.itemconfigure("entry", state="normal")
        draw_top()
        q = search.get().lower()
        shown = [b for b in books if q in b[0].lower() or q in b[1].lower()]
        if mode == "shelves":
            for i, name in enumerate(SHELVES):
                items = [b for b in shown if b[3] == name]
                draw_shelf(125 + i * 180, name, items)
        else:                                       # all books, 6 per row
            for i in range(3):
                draw_shelf(125 + i * 180, "All books" if i == 0 else "", shown[i*6:(i+1)*6])

    if message:
        text(215 if page == "library" else 230, 660, message, 10, True)   # what just happened

    c.tag_raise("entry")


# ---------- SEARCH BOX ----------
entry = tk.Entry(root, textvariable=search, bd=0, bg="#E4E1DC",
                 font=("Georgia", 10), fg="#555", relief="flat", highlightthickness=0)
c.create_window(452, 71, window=entry, anchor="w", width=470, tags="entry")
search.trace_add("write", lambda *a: draw())

run_tests()
draw()
root.mainloop()
