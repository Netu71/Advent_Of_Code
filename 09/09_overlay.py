#!/usr/bin/env python
# coding: utf-8

# In[1]:


import random
import time
import tkinter as tk
from collections import deque
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from pathlib import Path
from threading import Condition, Thread
from tkinter import filedialog, ttk


# # Day 9 – Part 1
# 
# ## Approach
# 
# The task is to reconstruct missing pipe segments on a circuit board and calculate the total printing time.
# 
# We use a queue-based approach to determine which pipe segments can be placed at unknown positions.
# 
# For each unknown position, we:
# 1. Start with all six possible pipe segments.
# 2. Check the neighbouring cells.
# 3. Remove pipe segments that are incompatible with their neighbours.
# 4. Replace the unknown cell if only one possibility remains.
# 5. Add its neighbours back to the queue.
# 
# This process continues until no more cells can be determined.

# ## Helper Functions
# 
# First, we define some helper functions to work with the circuit board.
# 
# - `getNeighbours()` returns the coordinates of adjacent cells.
# - `getNeighboursSymbols()` returns the symbols of adjacent cells.
# - `replace()` updates a cell and returns its neighbours.
# 
# Positions outside the board are represented by `#`.

# In[2]:


def getNeighbours(i, j, board):
    n = len(board)
    m = len(board[0])
    neighbours = []

    # Collect coordinates of all existing neighbouring cells
    if i + 1 < n:
        neighbours.append((i + 1, j, "Bottom"))

    if j + 1 < m:
        neighbours.append((i, j + 1, "Right"))

    if i - 1 >= 0:
        neighbours.append((i - 1, j, "Top"))

    if j - 1 >= 0:
        neighbours.append((i, j - 1, "Left"))

    return neighbours


# In[3]:


def getNeighboursSymbols(i, j, board):
    n = len(board)
    m = len(board[0])
    neighbours = []

    # Read the symbols of the four neighbouring cells
    # Use '#' if a neighbour is outside the board

    if i + 1 < n:
        neighbours.append((board[i + 1][j], "Bottom"))
    else:
        neighbours.append(("#", "Bottom"))

    if j + 1 < m:
        neighbours.append((board[i][j + 1], "Right"))
    else:
        neighbours.append(("#", "Right"))

    if i - 1 >= 0:
        neighbours.append((board[i - 1][j], "Top"))
    else:
        neighbours.append(("#", "Top"))

    if j - 1 >= 0:
        neighbours.append((board[i][j - 1], "Left"))
    else:
        neighbours.append(("#", "Left"))

    return neighbours


# In[4]:


def replace(i, j, board, c):

    # Replace the symbol at position (i, j)
    board[i] = board[i][:j] + c + board[i][j + 1:]

    # Return neighbouring cells for further inspection
    return getNeighbours(i, j, board)


# ## Reconstructing the Circuit Board
# 
# The main algorithm uses a queue to process all positions on the board.
# 
# Initially, every position is added to the queue. The four corners are assigned their corresponding pipe symbols.
# 
# For each unknown cell (`.`), we consider the six possible pipe segments:
# 
# `-`, `|`, `L`, `J`, `F`, `7`
# 
# We then examine its neighbours and eliminate incompatible possibilities.
# 
# If exactly one possible symbol remains, the cell is updated and its neighbours are added to the queue again.
# 
# This allows newly discovered pipe segments to help reconstruct other unknown cells.

# In[5]:


def fillBoard(board, on_step=None):
    # Optional observer for the visualizer; not required for solving.
    n = len(board) - 1
    m = len(board[0]) - 1

    # Add all board positions to the queue
    to_explore = list(product(range(len(board)), range(len(board[0]))))
    to_explore = [(x, y, "Top") for x, y in to_explore]
    to_explore = deque(to_explore)

    # Initialize the four corners
    for row, col, shape in ((0, 0, "F"), (n, 0, "L"), (0, m, "7"), (n, m, "J")):
        previous = board[row][col]
        if previous=="#":
            continue
        to_explore.extend(replace(row, col, board, shape))
        if on_step and previous != shape:
            on_step("corner", board, row=row, col=col, shape=shape)
    if on_step:
        on_step("queue", board)

    # Process positions until the queue is empty
    while len(to_explore) > 0:
        x, y, _ = to_explore.popleft()

        # Skip cells that are already known
        if board[x][y] != ".":
            continue

        # Start with all possible pipe segments
        choices = set(["-", "|", "L", "J", "F", "7"])
        if on_step:
            on_step("inspect", board, row=x, col=y, choices=choices)

        # Get the surrounding symbols
        neighbours = getNeighboursSymbols(x, y, board)

        # Remove possibilities that do not match the neighbours
        while len(neighbours) > 0:
            z, pos = neighbours.pop()

            # Unknown neighbours provide no information
            if z == ".":
                continue

            match pos:
                case "Bottom":
                    if z == "-" or z == "#" or z == "F" or z == "7":
                        choices = choices & set(["L", "J", "-"])
                    else:
                        choices = choices & set(["|", "F", "7"])

                case "Top":
                    if z == "-" or z == "#" or z == "L" or z == "J":
                        choices = choices & set(["-", "F", "7"])
                    else:
                        choices = choices & set(["|", "L", "J"])

                case "Left":
                    if z == "|" or z == "J" or z == "7" or z == "#":
                        choices = choices & set(["|", "F", "L"])
                    else:
                        choices = choices & set(["-", "J", "7"])

                case "Right":
                    if z == "|" or z == "F" or z == "L" or z == "#":
                        choices = choices & set(["|", "7", "J"])
                    else:
                        choices = choices & set(["F", "L", "-"])

            if on_step:
                on_step("filter", board, row=x, col=y, choices=choices, symbol=z, direction=pos)

        # Continue if the symbol cannot be determined uniquely
        if len(choices) != 1:
            if on_step:
                on_step("defer", board, row=x, col=y, choices=choices)
            continue

        # Replace the unknown cell with the remaining symbol
        choices = list(choices)
        arr = replace(x, y, board, choices[0])

        # Recheck neighbouring cells after the update
        to_explore.extend(arr)
        if on_step:
            on_step("place", board, row=x, col=y, choices=choices)


# ## Calculating the Printing Time
# 
# After reconstructing the board, we calculate the total printing time.
# 
# Each pipe symbol has a specific printing cost. The cost of each cell is multiplied by its position-dependent factor:
# 
# \[
# 1 + i + 1000 \cdot j
# \]
# 
# Here, `i` is the row index and `j` is the column index.
# 
# The total printing time is the sum of these values for all cells on the board.

# In[6]:


def calculatePrintTime(board):
    time = 0

    # Printing costs for the different pipe segments
    cost_dict = {
        "|": 2,
        "-": 3,
        "F": 5,
        "7": 7,
        "L": 11,
        "J": 13,
        ".": 0,
        "#": 0
    }

    # Calculate the weighted printing cost of each cell
    for i in range(len(board)):
        for j in range(len(board[i])):
            time += cost_dict[board[i][j]] * (1 + i + (j * 1000))

    return time


# # Part 2 – Backtracking
# 
# ## Approach
# 
# In Part 1, we reconstructed all pipe segments that could be determined uniquely.
# 
# In Part 2, all pipe segments must form one single closed loop.
# 
# We extend our existing queue-based algorithm with backtracking:
# 
# 1. Check the possible pipe shapes for unknown positions.
# 2. Select the position with the fewest possibilities.
# 3. Try one possible shape.
# 4. Apply `fillBoard()` again to reconstruct additional segments.
# 5. Reject configurations containing invalid loops.
# 6. Backtrack if the chosen shape leads to an invalid configuration.
# 
# This process continues until the entire board is reconstructed.

# In[8]:


# Define directions as (row, column) offsets
UP = (-1, 0)
DOWN = (1, 0)
LEFT = (0, -1)
RIGHT = (0, 1)

DIRECTIONS = [UP, DOWN, LEFT, RIGHT]

# Define the connections of each pipe shape
CONNECTIONS = {
    "|": {UP, DOWN},
    "-": {LEFT, RIGHT},
    "F": {DOWN, RIGHT},
    "7": {DOWN, LEFT},
    "L": {UP, RIGHT},
    "J": {UP, LEFT}
}


# In[9]:


def is_valid(board, row, col, shape):
    rows = len(board)
    cols = len(board[0])

    for dr, dc in DIRECTIONS:
        nr = row + dr
        nc = col + dc

        # Check if the shape connects in this direction
        connects = (dr, dc) in CONNECTIONS[shape]

        # A connection cannot leave the board or enter an obstacle
        if not (0 <= nr < rows and 0 <= nc < cols) or board[nr][nc] == "#":
            if connects:
                return False

        # Check connections to already known pipe segments
        elif board[nr][nc] in CONNECTIONS:
            neighbor = board[nr][nc]
            neighbor_connects = (-dr, -dc) in CONNECTIONS[neighbor]

            if connects != neighbor_connects:
                return False

    return True


# In[10]:


def has_invalid_loop(board, on_step=None):
    rows = len(board)
    cols = len(board[0])

    # Count all pipe positions, including unknown ones
    total_tiles = sum(tile != "#" for line in board for tile in line)
    visited = set()
    closed_count = 0

    for row in range(rows):
        for col in range(cols):

            if board[row][col] not in CONNECTIONS or (row, col) in visited:
                continue

            # Explore a connected component using DFS
            stack = [(row, col)]
            visited.add((row, col))

            component_size = 0
            component = []
            closed = True

            while stack:
                r, c = stack.pop()
                component_size += 1
                if on_step:
                    component.append((r, c))

                for dr, dc in CONNECTIONS[board[r][c]]:
                    nr = r + dr
                    nc = c + dc

                    if not (0 <= nr < rows and 0 <= nc < cols):
                        if on_step:
                            on_step("reject", board, component=component, reason="Pipe leaves the board.")
                        return True

                    neighbor = board[nr][nc]

                    # Unknown segments may extend the current path
                    if neighbor == ".":
                        closed = False
                        continue

                    # Reject incompatible connections
                    if neighbor not in CONNECTIONS:
                        if on_step:
                            on_step("reject", board, component=component, reason="Incompatible pipe connections.")
                        return True

                    if (-dr, -dc) not in CONNECTIONS[neighbor]:
                        if on_step:
                            on_step("reject", board, component=component, reason="Incompatible pipe connections.")
                        return True

                    if (nr, nc) not in visited:
                        visited.add((nr, nc))
                        stack.append((nr, nc))

            # A closed loop is only allowed if it contains all pipe tiles
            if closed and component_size < total_tiles:
                if on_step:
                    on_step("reject", board, component=component,
                            reason=f"Premature closed loop: {component_size} of {total_tiles} pipe fields.")
                return True
            if on_step and closed:
                closed_count += 1

    if on_step:
        on_step("loop_check", board, closed_count=closed_count)
    return False


# In[11]:


def find_next_tile(board, use_mrv=True, order=None):
    # By default, keep the original MRV search in row-major order.
    best_tile = None

    if order is None:
        order = ((row, col) for row in range(len(board)) for col in range(len(board[row])))

    for row, col in order:

        if board[row][col] != ".":
            continue

        # Determine valid shapes for this position
        possible_shapes = []

        for shape in CONNECTIONS:
            if is_valid(board, row, col, shape):
                possible_shapes.append(shape)

        if not use_mrv:
            return row, col, possible_shapes

        # Prefer the position with the fewest possibilities
        if best_tile is None or len(possible_shapes) < len(best_tile[2]):
            best_tile = (row, col, possible_shapes)

        # No valid shape means this configuration is impossible
        if len(possible_shapes) == 0:
            return best_tile

    return best_tile


# In[12]:


def solve_board(board, on_step=None, use_mrv=True, order=None, depth=0):
    if on_step:
        on_step("state", board)

    # Apply our existing queue-based reconstruction
    fillBoard(board, on_step)

    # Reject configurations containing invalid loops
    if has_invalid_loop(board, on_step):
        return None

    # Find the next unknown position
    next_tile = find_next_tile(board, use_mrv, order)

    # All positions have been reconstructed
    if next_tile is None:
        return board

    row, col, possible_shapes = next_tile
    if on_step:
        on_step("select", board, row=row, col=col, choices=possible_shapes, depth=depth)
        if not possible_shapes:
            on_step("reject", board, component=[(row, col)], reason="No valid shape for the selected field.")

    # Try every remaining possibility
    for shape in possible_shapes:

        # Copy the board before making a guess
        new_board = board.copy()

        # Insert the chosen symbol
        replace(row, col, new_board, shape)
        if on_step:
            on_step("guess", new_board, row=row, col=col, shape=shape, choices=possible_shapes)

        # Continue solving with the new configuration
        result = solve_board(new_board, on_step, use_mrv, order, depth + 1)

        if result is not None:
            return result
        if on_step:
            on_step("backtrack", board, row=row, col=col, shape=shape, choices=possible_shapes)

    # No possibility worked, so backtrack
    return None


# ## Execution
# 
# The `main()` function reads the input file and reconstructs the circuit board.
# 
# Afterwards, it calculates and prints the total printing time.
# 
# The input file path is passed as a command-line argument, allowing the solution to run with Pixi.

# In[7]:


def main(input_path):

    # Read the input file
    with open(input_path, "r", encoding="utf-8") as file:
        board = [line.strip() for line in file]

    # Part 1: Queue-based reconstruction
    fillBoard(board)
    print("Part 1:", calculatePrintTime(board))

    # Part 2: Complete reconstruction using backtracking
    solved_board = solve_board(board.copy())

    if solved_board is not None:
        print("Part 2:", calculatePrintTime(solved_board))
    else:
        print("No valid solution found.")


# Below is the implementation of the overlay.
# ============================== OVERLAY ==============================

DEMO = """......
....-.
.|F...
......
.....7
......""".splitlines()

DELAY = 50       # Normal speed, in milliseconds
FAST_DELAY = 0.1  # At most ten visible updates per second in fast mode

BG = "#111827"
PANEL = "#1c2636"
CELL = "#172232"
GRID = "#314156"
TEXT = "#e5eaf2"
GIVEN = "#94a3b8"
UNKNOWN = "#f5bb60"
DEDUCED = "#56d69b"
GUESS = "#bb9af7"
ACTIVE = "#60a5fa"
ERROR = "#fa7d83"


@dataclass
class Frame:
    # A snapshot of the solver at a particular step.
    board: list
    kind: str = "ready"
    data: dict = None
    phase: str = "Ready"
    guesses: set = None
    steps: int = 0
    cost1: int = None
    cost2: int = None
    finished: bool = False


class Playback:
    # Run the solver in a background thread and publish snapshots.

    def __init__(self, board, part1_only, mrv):
        # Initialize the playback state and start the solver in a background thread.
        self.condition = Condition()
        self.fast = False
        self.permit = False
        self.stopped = False
        self.frame = None
        self.guesses = set()
        self.steps = 0
        self.last_frame = 0
        self.phase = "Part 1"
        self.cost1 = self.cost2 = None
        self.part1_only = part1_only
        Thread(target=self.solve, args=(board.copy(), mrv), daemon=True).start()

    def set_fast(self, fast):
        # Enable or disable fast mode and notify the solver thread.
        with self.condition:
            self.fast = fast
            self.permit = False
            self.condition.notify()

    def next_frame(self):
        # Retrieve the latest frame or request the next solver step.
        with self.condition:
            frame = self.frame
            self.frame = None
            self.permit = frame is None
            self.condition.notify()
            return frame

    def stop(self):
        # Signal the background solver to stop its execution.
        with self.condition:
            self.stopped = True
            self.condition.notify()

    def observe(self, kind, board, **data):
        # This callback is called by the original solving functions.
        if kind == "state":
            return

        if kind == "guess":
            self.guesses.add((data["row"], data["col"]))
        elif kind == "backtrack":
            self.guesses.discard((data["row"], data["col"]))

        with self.condition:
            # In normal mode, wait until the UI requests the next step.
            while not self.stopped and not self.fast and not self.permit:
                self.condition.wait()
            if self.stopped:
                raise InterruptedError

            self.steps += 1
            finished = kind in ("solved", "failure") or (kind == "part1_done" and self.part1_only)
            now = time.monotonic()

            # Avoid copying and rendering millions of intermediate states.
            if self.fast and not finished and now - self.last_frame < FAST_DELAY:
                return

            self.permit = False
            self.last_frame = now
            self.frame = Frame(board.copy(), kind, data, self.phase, self.guesses.copy(),
                               self.steps, self.cost1, self.cost2, finished)

    def solve(self, board, mrv):
        try:
            # Part 1: use the original reconstruction algorithm.
            fillBoard(board, on_step=self.observe)
            self.cost1 = calculatePrintTime(board)
            self.observe("part1_done", board)

            if self.part1_only:
                return

            # Part 2: use the original backtracking algorithm.
            self.phase = "Part 2"
            self.observe("start", board)

            # The demo uses a fixed shuffled order to make MRV easy to compare.
            order = None
            if len(board) < 50:
                order = list(product(range(len(board)), range(len(board[0]))))
                random.Random(42).shuffle(order)

            result = solve_board(board.copy(), on_step=self.observe, use_mrv=mrv, order=order)
            if result is None:
                self.observe("failure", board, reason="No valid solution found.")
            else:
                self.cost2 = calculatePrintTime(result)
                self.observe("solved", result)

        except InterruptedError:
            pass  # Reset or close was clicked.
        except RecursionError:
            try:
                self.observe("failure", board, reason="Recursion limit reached.")
            except InterruptedError:
                pass


# -------------------------- Draw the board ---------------------------

@lru_cache(maxsize=512)
def pipe_tile(symbol, background, color, border, size):
    # Create the pixels of a single cell, and reuse identical cells.
    bg = bytes.fromhex(background[1:])
    ink = bytes.fromhex(color[1:])
    edge = bytes.fromhex(border[1:])
    pixels = bytearray(bg * size * size)
    center = size // 2

    def pixel(x, y, rgb):
        # Set the color of a single pixel within the tile boundaries.
        if 0 <= x < size and 0 <= y < size:
            index = 3 * (y * size + x)
            pixels[index:index + 3] = rgb

    if size >= 8 or background != border:
        for i in range(size):
            pixel(i, 0, edge)
            pixel(i, size - 1, edge)
            pixel(0, i, edge)
            pixel(size - 1, i, edge)

    if symbol in CONNECTIONS:
        thickness = max(1, round(size * .17))
        for dr, dc in CONNECTIONS[symbol]:
            for distance in range(center + 1):
                for offset in range(-(thickness // 2), thickness - thickness // 2):
                    pixel(center + dc * distance + abs(dr) * offset,
                          center + dr * distance + abs(dc) * offset, ink)
    elif symbol == ".":
        radius = min(5, round(size * .18))
        for y in range(-radius, radius + 1):
            for x in range(-radius, radius + 1):
                if x*x + y*y <= radius*radius:
                    pixel(center + x, center + y, ink)

    # Split the cell image into rows so adjacent cells can be joined.
    return tuple(bytes(pixels[i:i + size * 3]) for i in range(0, len(pixels), size * 3))


def tile_colors(symbol, original, guessed, selected, neighbor, rejected, size):
    # Determine the colors of a tile based on its current state.
    fill, color, border = CELL, GIVEN, GRID if size >= 8 else CELL
    if symbol == "#":
        fill = "#0b111c"
    elif symbol == ".":
        color = UNKNOWN
    elif original == ".":
        color = GUESS if guessed else DEDUCED

    if neighbor:
        fill, border = "#243b55", ACTIVE
    if selected:
        fill, border = "#294c75", ACTIVE
    if rejected:
        fill, color, border = "#562e3a", ERROR, ERROR
    return fill, color, border


@lru_cache(maxsize=512)
def image_row(original, current, guesses, selected, neighbors, rejected, size):
    # Render and cache an entire board row by combining individual tiles.
    tiles = []
    for col, symbol in enumerate(current):
        fill, color, border = tile_colors(symbol, original[col], col in guesses,
                                         col == selected, col in neighbors, col in rejected, size)
        tiles.append(pipe_tile(symbol, fill, color, border, size))

    # Join the corresponding pixel rows of all cells in this board row.
    return b"".join(b"".join(row) for row in zip(*tiles))


class BoardView(tk.Canvas):
    #Draw small boards with smooth lines and large boards as one image

    def __init__(self, parent):
        # Initialize the board canvas and handle window resizing.
        super().__init__(parent, bg=BG, highlightthickness=0, width=320, height=300)
        self.original = None
        self.frame = None
        self.bind("<Configure>", lambda event: self.draw())

    def show(self, original, frame):
        # Update the board state and trigger a redraw.
        self.original = original
        self.frame = frame
        self.draw()

    def draw(self):
        # Render the current board using canvas elements or a combined image.
        if self.frame is None:
            return

        board = self.frame.board
        data = self.frame.data or {}
        size = min((self.winfo_width() - 24) // len(board[0]),
                   (self.winfo_height() - 24) // len(board))
        if size < 1:
            return

        row, col = data.get("row"), data.get("col")
        neighbors = []
        if row is not None:
            neighbors = [(r, c) for r, c, direction in getNeighbours(row, col, board)
                         if self.frame.kind != "filter" or direction == data["direction"]]
        rejected = data.get("component", [])
        if self.frame.kind == "backtrack":
            rejected = [(row, col)]

        # Smooth vector lines for the demo. Large inputs still use the fast image.
        if len(board) * len(board[0]) <= 400 and size >= 8:
            self.draw_small(board, size, (row, col), set(neighbors), set(rejected))
            return

        # Group highlighted positions by row for the image cache.
        def by_row(positions):
            result = {}
            for r, c in positions:
                result.setdefault(r, []).append(c)
            return result

        gs = by_row(self.frame.guesses or [])
        ns = by_row(neighbors)
        rs = by_row(rejected)
        rows = []
        for r, line in enumerate(board):
            rows.append(image_row(self.original[r], line, frozenset(gs.get(r, [])),
                                  col if r == row else None, frozenset(ns.get(r, [])),
                                  frozenset(rs.get(r, [])), size))

        # PPM is an image format directly supported by Tkinter.
        header = f"P6\n{len(board[0]) * size} {len(board) * size}\n255\n".encode()
        self.photo = tk.PhotoImage(data=header + b"".join(rows), format="PPM")
        self.delete("all")
        self.create_image(self.winfo_width() / 2, self.winfo_height() / 2, image=self.photo)


    def draw_small(self, board, size, selected, neighbors, rejected):
        # Draw small boards using pipe lines, rectangles and circles.
        self.delete("all")
        x0 = (self.winfo_width() - len(board[0]) * size) / 2
        y0 = (self.winfo_height() - len(board) * size) / 2
        guesses = self.frame.guesses or set()

        for r, line in enumerate(board):
            for c, symbol in enumerate(line):
                position = (r, c)
                fill, color, border = tile_colors(symbol, self.original[r][c], position in guesses,
                                                 position == selected, position in neighbors,
                                                 position in rejected, size)
                x, y = x0 + c * size, y0 + r * size
                self.create_rectangle(x, y, x + size, y + size, fill=fill, outline=border)
                cx, cy = x + size / 2, y + size / 2

                if symbol in CONNECTIONS:
                    (dr1, dc1), (dr2, dc2) = CONNECTIONS[symbol]
                    self.create_line(cx + dc1 * size / 2, cy + dr1 * size / 2,
                                     cx, cy, cx + dc2 * size / 2, cy + dr2 * size / 2,
                                     fill=color, width=size * .17, joinstyle="round",
                                     capstyle="butt")
                elif symbol == ".":
                    radius = min(5, size * .18)
                    self.create_oval(cx - radius, cy - radius, cx + radius, cy + radius,
                                     fill=color, outline="")


# ----------------------------- Interface -----------------------------

class Visualizer:
    def __init__(self, root):
        # Initialize the visualizer and its default settings.
        self.root = root
        self.original = DEMO.copy()
        self.filename = "Built-in demo"
        self.worker = None
        self.running = False
        self.timer = None
        self.frame = Frame(self.original)
        self.fast = tk.BooleanVar(value=False)
        self.mode = tk.StringVar(value="Both parts")
        self.search = tk.StringVar(value="MRV")
        self.build()
        self.reset()

    def build(self):
        # Build the graphical user interface and its controls.
        self.root.title("Day 9 | Circuit Board Solver")
        self.root.geometry("1130x820")
        self.root.minsize(820, 720)
        self.root.configure(bg=BG)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 10))
        style.configure("TButton", background="#2b3a4e", foreground=TEXT, padding=6)
        style.configure("Run.TButton", background="#247c62", foreground="white")
        style.configure("TCheckbutton", background=BG, foreground=TEXT)
        style.configure("Panel.TFrame", background=PANEL)

        outer = ttk.Frame(self.root, padding=16)
        outer.pack(fill="both", expand=True)
        header = ttk.Frame(outer)
        header.pack(fill="x")
        ttk.Label(header, text="Day 9  /  Circuit Board Solver",
                  font=("Segoe UI", 19, "bold")).pack(side="left")
        self.phase = ttk.Label(header, font=("Segoe UI", 11, "bold"), foreground=DEDUCED)
        self.phase.pack(side="right")

        files = ttk.Frame(outer)
        files.pack(fill="x", pady=5)
        ttk.Button(files, text="Open input", command=self.open_input).pack(side="left")
        ttk.Button(files, text="Demo", command=self.demo).pack(side="left", padx=5)
        self.source = ttk.Label(files)
        self.source.pack(side="left", expand=True)
        for name, variable, values in (("Mode", self.mode, ("Both parts", "Part 1 only")),
                                        ("Search", self.search, ("MRV", "No MRV"))):
            ttk.Label(files, text=name).pack(side="left", padx=5)
            combo = ttk.Combobox(files, textvariable=variable, values=values, state="readonly", width=12)
            combo.pack(side="left")
            combo.bind("<<ComboboxSelected>>", lambda event: self.reset())

        controls = ttk.Frame(outer)
        controls.pack(fill="x", pady=5)
        ttk.Button(controls, text="Start / Resume", command=self.start,
                   style="Run.TButton").pack(side="left", padx=(0, 5))
        for name, command in (("Pause", self.pause), ("Step", self.step), ("Reset", self.reset)):
            ttk.Button(controls, text=name, command=command).pack(side="left", padx=(0, 5))
        ttk.Checkbutton(controls, text="Fast mode", variable=self.fast).pack(side="right")

        legend = ttk.Frame(outer)
        legend.pack(fill="x", pady=5)
        for name, color in (("Given", GIVEN), ("Unknown", UNKNOWN), ("Reconstructed", DEDUCED),
                            ("Guess", GUESS), ("Active / neighbor", ACTIVE), ("Rejected", ERROR)):
            ttk.Label(legend, text="● " + name, foreground=color).pack(side="left", padx=(0, 14))

        boards = ttk.Frame(outer)
        boards.pack(fill="both", expand=True)
        views = []
        for name in ("Original input", "Current solver state"):
            panel = ttk.Frame(boards, padding=8, style="Panel.TFrame")
            panel.pack(side="left", fill="both", expand=True, padx=4)
            ttk.Label(panel, text=name, background=PANEL, font=("Segoe UI", 11, "bold")).pack(anchor="w")
            view = BoardView(panel)
            view.pack(fill="both", expand=True)
            views.append(view)
        self.original_view, self.current_view = views

        inspector = ttk.Frame(outer, style="Panel.TFrame", padding=9)
        inspector.pack(fill="x", pady=8)
        text = ttk.Frame(inspector, style="Panel.TFrame")
        text.pack(side="left", fill="x", expand=True)
        ttk.Label(text, text="Current event", background=PANEL, font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.message = ttk.Label(text, background=PANEL, wraplength=560)
        self.message.pack(anchor="w", pady=4)
        self.candidates = tk.Canvas(inspector, bg=PANEL, width=290, height=58, highlightthickness=0)
        self.candidates.pack(side="right")

        metrics = ttk.Frame(outer)
        metrics.pack(fill="x")
        self.cost_labels = []
        for name in ("Part 1 cost", "Part 2 cost"):
            panel = ttk.Frame(metrics, style="Panel.TFrame", padding=9)
            panel.pack(side="left", fill="x", expand=True, padx=4)
            ttk.Label(panel, text=name, background=PANEL).pack(anchor="w")
            label = ttk.Label(panel, text="—", background=PANEL, font=("Segoe UI", 14, "bold"))
            label.pack(anchor="w")
            self.cost_labels.append(label)

        self.root.bind("<space>", lambda event: self.pause() if self.running else self.start())
        self.root.bind("<Right>", lambda event: self.step())

    def open_input(self):
        # Load a selected input file and reset the visualization.
        self.pause()
        path = filedialog.askopenfilename(filetypes=[("Text files", "*.txt")])
        if path:
            self.original = Path(path).read_text().strip().splitlines()
            self.filename = Path(path).name
            self.fast.set(len(self.original) >= 50)
            self.reset()

    def demo(self):
        # Load the built-in demonstration board.
        self.original = DEMO.copy()
        self.filename = "Built-in demo"
        self.fast.set(False)
        self.reset()

    def reset(self):
        # Stop the current solver and restore the original board state.
        self.pause()
        if self.worker:
            self.worker.stop()
        self.worker = None
        self.frame = Frame(self.original)
        self.source.config(text=f"{self.filename}  •  {len(self.original)} × {len(self.original[0])}")
        self.original_view.show(self.original, self.frame)
        self.render()

    def start_worker(self):
        # Create a background solver using the selected settings.
        if self.worker is None:
            self.worker = Playback(self.original, self.mode.get() == "Part 1 only",
                                   self.search.get() == "MRV")

    def start(self):
        # Start or resume the visualization.
        if not self.running and not self.frame.finished:
            self.pause()
            self.start_worker()
            self.running = True
            self.tick()

    def pause(self):
        # Pause the visualization and cancel scheduled updates.
        self.running = False
        if self.worker:
            self.worker.set_fast(False)
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None

    def step(self):
        # Advance the visualization by a single solver event.
        self.pause()
        if not self.frame.finished:
            self.start_worker()
            self.tick()

    def tick(self):
        # Retrieve the next frame and schedule further visualization updates.
        self.timer = None
        fast = self.running and self.fast.get()
        self.worker.set_fast(fast)
        frame = self.worker.next_frame()
        if frame is None:
            # The worker may still be busy; check again without blocking the UI.
            self.timer = self.root.after(10, self.tick)
            return
        self.frame = frame
        self.render()
        if frame.finished:
            self.running = False
        elif self.running:
            self.timer = self.root.after(20 if fast else DELAY, self.tick)

    def render(self):
        # Update the board, event description, candidates and printing costs.
        frame = self.frame
        data = frame.data or {}
        self.current_view.show(self.original, frame)
        self.phase.config(text=f"{frame.phase}  •  {frame.steps:,} steps")

        position = (data.get("row"), data.get("col"))
        choices = data.get("choices")
        if frame.kind == "corner":
            choices = [data["shape"]]
        shape = data.get("shape", "")
        if frame.kind == "place":
            shape = choices[0]
        messages = {
            "ready": "Ready to start.",
            "queue": "Added all positions to the queue.",
            "corner": f"Corner {position}: {data.get('shape')}",
            "inspect": f"Inspecting field {position}. Start with six pipe shapes.",
            "filter": f"Checking neighbor {data.get('direction')}: {data.get('symbol')}",
            "defer": f"Field {position} cannot be uniquely determined.",
            "place": f"Placed {shape} at {position}.",
            "loop_check": "DFS found no invalid closed component.",
            "reject": data.get("reason"),
            "select": f"{self.search.get()} selects {position}. Depth: {data.get('depth')}",
            "guess": f"Trying {data.get('shape')} at {position}.",
            "backtrack": f"Undoing {data.get('shape')} at {position}.",
            "part1_done": "Part 1 finished.",
            "start": "Starting Part 2: search for one closed loop.",
            "solved": "Solved: all pipes form one closed circuit.",
            "failure": data.get("reason"),
        }
        self.message.config(text=messages[frame.kind])
        self.draw_candidates(choices)
        for label, cost in zip(self.cost_labels, (frame.cost1, frame.cost2)):
            label.config(text="—" if cost is None else f"{cost:,}")

    def draw_candidates(self, choices):
        # Display the six pipe shapes and highlight the remaining candidates.
        canvas = self.candidates
        canvas.delete("all")
        label = "No field selected" if choices is None else f"{len(choices)} / 6 candidate shapes remain"
        canvas.create_text(4, 8, text=label, anchor="w", fill=GIVEN)
        for i, shape in enumerate(CONNECTIONS):
            x, y = 24 + i * 48, 36
            color = GIVEN if choices is None else DEDUCED if shape in choices else GRID
            canvas.create_rectangle(x-20, y-20, x+20, y+20, fill=CELL, outline=GRID)
            for dr, dc in CONNECTIONS[shape]:
                canvas.create_line(x, y, x + dc*15, y + dr*15, fill=color, width=5, capstyle="round")
            if choices is not None and shape not in choices:
                canvas.create_line(x-13, y-13, x+13, y+13, fill=ERROR, width=2)
                canvas.create_line(x-13, y+13, x+13, y-13, fill=ERROR, width=2)


if __name__ == "__main__":
    root = tk.Tk()
    Visualizer(root)
    root.mainloop()
