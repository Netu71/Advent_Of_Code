#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import sys

if "ipykernel" in sys.modules:
    input_path = "input.txt"
else:
    input_path = sys.argv[1]


# ## Part 1
# 
# ### Read the input
# 
# Read the damaged mainboard from the input file and store
# it as a two-dimensional list.

# In[1]:


with open(input_path, "r") as file:
    board = [list(line.strip()) for line in file]

rows = len(board)
cols = len(board[0])


# ### Define directions and trace shapes
# 
# Define the four possible directions and map each trace
# shape to its two connections.
# Also define the base printing time of each trace.

# In[2]:


# Define directions as (row, column) offsets
UP = (-1, 0)
DOWN = (1, 0)
LEFT = (0, -1)
RIGHT = (0, 1)

directions = [UP, DOWN, LEFT, RIGHT]

# Define the connections of each trace shape
connections = {
    "|": {UP, DOWN},
    "-": {LEFT, RIGHT},
    "F": {DOWN, RIGHT},
    "7": {DOWN, LEFT},
    "L": {UP, RIGHT},
    "J": {UP, LEFT}
}

# Define the base printing times in microseconds
print_times = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13
}


# ### Validate a trace shape
# 
# Check whether a trace shape can be placed at a given
# position without violating the connections of neighboring
# tiles, obstructions or the boundaries of the board.

# In[3]:


def is_valid(board, row, col, shape):

    for dr, dc in directions:
        # Calculate the position of the neighboring tile
        nr = row + dr
        nc = col + dc

        # Check whether the current shape connects to the neighbor
        connects = (dr, dc) in connections[shape]

        # Check boundaries and obstructions
        if not (0 <= nr < rows and 0 <= nc < cols) \
                or board[nr][nc] == "#":
            if connects:
                return False

        # Check connections of known neighboring traces
        elif board[nr][nc] in connections:
            neighbor = board[nr][nc]

            # Check the connection in the opposite direction
            neighbor_connects = (-dr, -dc) in connections[neighbor]

            if connects != neighbor_connects:
                return False

    return True


# ### Reconstruct damaged traces
# 
# Iterate over all damaged tiles and determine their
# possible trace shapes.
# 
# If exactly one valid shape exists, replace the damaged tile.
# 
# Repeat this process until no further traces can be determined.

# In[4]:


def repair_board(board):

    changed = True

    while changed:

        changed = False

        for row in range(rows):
            for col in range(cols):

                # Only examine damaged traces
                if board[row][col] != ".":
                    continue

                possible_shapes = []

                # Check all six possible trace shapes
                for shape in connections:

                    if is_valid(board, row, col, shape):
                        possible_shapes.append(shape)

                # Repair the trace if its shape is unique
                if len(possible_shapes) == 1:

                    board[row][col] = possible_shapes[0]
                    changed = True

    return board


board = repair_board(board)


# ### Calculate the total printing time
# 
# Calculate the printing time of each known trace by
# multiplying its base printing time with its position factor.
# 
# Ignore obstructions and remaining damaged traces.

# In[5]:


def calculate_print_time(board):

    total_time = 0

    for row in range(rows):
        for col in range(cols):
            shape = board[row][col]

            # Only consider known trace shapes
            if shape in print_times:
                position_factor = 1 + row + 1000 * col
                total_time += print_times[shape] * position_factor
    return total_time


result = calculate_print_time(board)

print("Part 1:", result)


# ## Part 2
# 
# ### Detect invalid closed loops
# 
# Use depth-first search to explore connected traces.
# 
# If a closed loop does not contain every trace on the board,
# the current configuration cannot lead to a valid solution.

# In[6]:


def has_invalid_loop(board):

    # Count all damaged and undamaged traces
    total_tiles = sum(tile != "#" for line in board for tile in line)
    visited = set()

    for row in range(rows):
        for col in range(cols):

            # Skip unknown, blocked and already visited tiles
            if board[row][col] not in connections or (row, col) in visited:
                continue

            # Initialize depth-first search
            stack = [(row, col)]
            visited.add((row, col))
            component_size = 0
            closed = True

            while stack:
                r, c = stack.pop()
                component_size += 1

                # Follow the connections of the current trace
                for dr, dc in connections[board[r][c]]:
                    nr = r + dr
                    nc = c + dc

                    # Check board boundaries
                    if not (0 <= nr < rows and 0 <= nc < cols):
                        return True

                    neighbor = board[nr][nc]

                    # Unknown traces indicate an open connection
                    if neighbor == ".":
                        closed = False
                        continue

                    # Check whether the connection is valid
                    if neighbor not in connections:
                        return True

                    if (-dr, -dc) not in connections[neighbor]:
                        return True

                    # Visit the neighboring trace
                    if (nr, nc) not in visited:
                        visited.add((nr, nc))
                        stack.append((nr, nc))

            # Reject closed loops that do not contain all traces
            if closed and component_size < total_tiles:
                return True

    return False


# ### Select the next damaged tile
# 
# Determine the possible shapes of every remaining damaged tile.
# 
# Select the tile with the fewest possible shapes to reduce
# the number of branches during backtracking.

# In[7]:


def find_next_tile(board):

    best_tile = None

    for row in range(rows):
        for col in range(cols):

            # Only examine damaged traces
            if board[row][col] != ".":
                continue
            possible_shapes = []

            # Determine all valid shapes
            for shape in connections:
                if is_valid(board, row, col, shape):
                    possible_shapes.append(shape)

            # Select the tile with the fewest possibilities
            if best_tile is None or len(possible_shapes) < len(best_tile[2]):

                best_tile = (row, col, possible_shapes)

            # Stop if a tile has no valid shape
            if len(possible_shapes) == 0:
                return best_tile

    return best_tile


# ### Solve the board using backtracking
# 
# Apply constraint propagation to repair all unambiguous traces.
# 
# Reject configurations containing invalid closed loops.
# 
# Select the damaged tile with the fewest possible shapes
# and recursively explore each possible configuration.
# 
# Return the first completely repaired valid board.

# In[8]:


def solve_board(board):

    # Repair all unambiguous traces using Part 1
    board = repair_board(board)

    # Reject configurations with invalid closed loops
    if has_invalid_loop(board):
        return None

    # Select the next damaged tile
    next_tile = find_next_tile(board)

    # Return the board if all traces have been repaired
    if next_tile is None:
        return board

    row, col, possible_shapes = next_tile

    # Try every possible shape
    for shape in possible_shapes:

        # Create an independent copy of the board
        new_board = [line.copy() for line in board]

        # Insert the current shape
        new_board[row][col] = shape

        # Recursively solve the modified board
        result = solve_board(new_board)

        # Return the solution if successful
        if result is not None:
            return result

    # Backtrack if no valid solution was found
    return None


# ### Calculate the final printing time
# 
# Solve the remaining damaged traces and calculate the
# total printing time of the fully repaired mainboard
# using the function from Part 1.

# In[9]:


# Create a copy of the board from Part 1
solved_board = solve_board([line.copy() for line in board])

if solved_board is not None:

    result = calculate_print_time(solved_board)

    print("Part 2:", result)

else:

    print("No valid solution found.")


# In[ ]:




