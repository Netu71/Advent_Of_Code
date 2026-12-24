#!/usr/bin/env python
# coding: utf-8

# In[1]:


import sys 
from itertools import product
from collections import deque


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
    neighbours = []

    # Collect coordinates of all existing neighbouring cells
    if i + 1 < n:
        neighbours.append((i + 1, j, "Bottom"))

    if j + 1 < n:
        neighbours.append((i, j + 1, "Right"))

    if i - 1 >= 0:
        neighbours.append((i - 1, j, "Top"))

    if j - 1 >= 0:
        neighbours.append((i, j - 1, "Left"))

    return neighbours


# In[3]:


def getNeighboursSymbols(i, j, board):
    n = len(board)
    neighbours = []

    # Read the symbols of the four neighbouring cells
    # Use '#' if a neighbour is outside the board

    if i + 1 < n:
        neighbours.append((board[i + 1][j], "Bottom"))
    else:
        neighbours.append(("#", "Bottom"))

    if j + 1 < n:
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


def fillBoard(board):
    n = len(board) - 1

    # Add all board positions to the queue
    to_explore = list(product(range(len(board)), range(len(board))))
    to_explore = [(x, y, "Top") for x, y in to_explore]
    to_explore = deque(to_explore)

    # Initialize the four corners
    to_explore.extend(replace(0, 0, board, "F"))
    to_explore.extend(replace(n, 0, board, "L"))
    to_explore.extend(replace(0, n, board, "7"))
    to_explore.extend(replace(n, n, board, "J"))

    # Process positions until the queue is empty
    while len(to_explore) > 0:
        x, y, _ = to_explore.popleft()

        # Skip cells that are already known
        if board[x][y] != ".":
            continue

        # Start with all possible pipe segments
        choices = set(["-", "|", "L", "J", "F", "7"])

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

        # Continue if the symbol cannot be determined uniquely
        if len(choices) != 1:
            continue

        # Replace the unknown cell with the remaining symbol
        choices = list(choices)
        arr = replace(x, y, board, choices[0])

        # Recheck neighbouring cells after the update
        to_explore.extend(arr)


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
        for j in range(len(board)):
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


def has_invalid_loop(board):
    rows = len(board)
    cols = len(board[0])

    # Count all pipe positions, including unknown ones
    total_tiles = sum(tile != "#" for line in board for tile in line)
    visited = set()

    for row in range(rows):
        for col in range(cols):

            if board[row][col] not in CONNECTIONS or (row, col) in visited:
                continue

            # Explore a connected component using DFS
            stack = [(row, col)]
            visited.add((row, col))

            component_size = 0
            closed = True

            while stack:
                r, c = stack.pop()
                component_size += 1

                for dr, dc in CONNECTIONS[board[r][c]]:
                    nr = r + dr
                    nc = c + dc

                    if not (0 <= nr < rows and 0 <= nc < cols):
                        return True

                    neighbor = board[nr][nc]

                    # Unknown segments may extend the current path
                    if neighbor == ".":
                        closed = False
                        continue

                    # Reject incompatible connections
                    if neighbor not in CONNECTIONS:
                        return True

                    if (-dr, -dc) not in CONNECTIONS[neighbor]:
                        return True

                    if (nr, nc) not in visited:
                        visited.add((nr, nc))
                        stack.append((nr, nc))

            # A closed loop is only allowed if it contains all pipe tiles
            if closed and component_size < total_tiles:
                return True

    return False


# In[11]:


def find_next_tile(board):
    best_tile = None

    for row in range(len(board)):
        for col in range(len(board[row])):

            if board[row][col] != ".":
                continue

            # Determine valid shapes for this position
            possible_shapes = []

            for shape in CONNECTIONS:
                if is_valid(board, row, col, shape):
                    possible_shapes.append(shape)

            # Prefer the position with the fewest possibilities
            if best_tile is None or len(possible_shapes) < len(best_tile[2]):
                best_tile = (row, col, possible_shapes)

            # No valid shape means this configuration is impossible
            if len(possible_shapes) == 0:
                return best_tile

    return best_tile


# In[12]:


def solve_board(board):

    # Apply our existing queue-based reconstruction
    fillBoard(board)

    # Reject configurations containing invalid loops
    if has_invalid_loop(board):
        return None

    # Find the next unknown position
    next_tile = find_next_tile(board)

    # All positions have been reconstructed
    if next_tile is None:
        return board

    row, col, possible_shapes = next_tile

    # Try every remaining possibility
    for shape in possible_shapes:

        # Copy the board before making a guess
        new_board = board.copy()

        # Insert the chosen symbol
        replace(row, col, new_board, shape)

        # Continue solving with the new configuration
        result = solve_board(new_board)

        if result is not None:
            return result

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


if __name__ == "__main__" and "ipykernel" not in sys.modules:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python 09.py <input_file>")

    main(sys.argv[1])

