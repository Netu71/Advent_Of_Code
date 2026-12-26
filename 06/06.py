#!/usr/bin/env python
# coding: utf-8

# ## **Part 1**

# The input contains a manual describing the connections
# between individual lights.
# 
# Each line contains a light and its connected neighbours.

# In[12]:


import math
import sys
from collections import deque

# Use the provided input path when executed as a Python script
if "__file__" in globals() and len(sys.argv) > 1:
    input_path = sys.argv[1]
else:
    input_path = "input.txt"

# Load the manual from the input file
with open(input_path, 'r') as file:
    manual = [line.strip() for line in file]


# ### Completing the manual
# 
# The original manual does not necessarily contain every
# connection in both directions.
# 
# We construct an adjacency list using a dictionary
# and ensure that each connection is bidirectional.

# In[ ]:


def completeManual(manual):
    completed_manual = {}

    # Process every entry in the manual
    for line in manual:
        line = line.split("-")
        light = line[0]
        connected = line[1].split(",")

        if light not in completed_manual: completed_manual[light] = []

        # Add each connection in both directions
        for c in connected:
            completed_manual[light].append(c)
            if c not in completed_manual: completed_manual[c] = []
            completed_manual[c].append(light)

    return completed_manual


# ### Reconstructing the grid
# 
# We determine the dimensions of the square grid using
# the total number of lights.
# 
# A corner can be identified by having exactly two
# connected neighbours.
# 
# Starting from one corner, we gradually reconstruct
# the grid using a queue of positions to explore.
# 
# A light can be placed if an adjacent light has only
# one remaining connection or if two adjacent lights
# share a suitable common neighbour.

# In[ ]:


def makeGrid(manual):

    # Determine the dimensions and initialize an empty grid
    n = int(math.sqrt(len(manual)))
    grid = [[0 for _ in range(n)] for _ in range(n)]

    # Identify the corners and select a starting corner
    corner = [c for c in manual if len(manual[c]) == 2]
    cor = corner[3]
    grid[0][0] = cor

    # Place the two direct neighbours of the starting corner
    grid[0][1] = manual[cor][0]
    grid[1][0] = manual[cor][1]

    # Initialize the queue with the next positions to explore
    front = deque()
    front.append((0,2))
    front.append((1,1))
    front.append((2,0))

    # Store placed lights and remove resolved connections
    placed = [grid[0][0]]
    manual = removeFromManual(manual,placed,grid[1][0])
    placed.append(grid[1][0])
    manual = removeFromManual(manual,placed,grid[0][1])
    placed.append(grid[0][1])

    # Continue until all queued positions have been processed
    while len(front) > 0:
        could_place = False
        coord = front.popleft()
        i = coord[0]
        j = coord[1]

        # Consider the upper and left neighbours
        neighbours = [(i-1,j),(i,j-1)]

        for n0 in neighbours:
            ni1 = n0[0]
            nj1 = n0[1]
            x = grid[ni1][nj1]

            # Skip empty positions
            if x == 0:continue

            # Place the light if only one connection remains
            if len(manual[x]) == 1 :
                grid[i][j] = manual[x][0]
                manual = removeFromManual(manual,placed,grid[i][j])
                placed.append(grid[i][j])
                could_place = True

                # Add the next positions to the queue
                if (i+1 < n) and ((i+1,j) not in front): front.append((i+1,j))
                if (j+1 < n) and ((i,j+1) not in front): front.append((i,j+1))
                break

            if ni1 < 0 or nj1 < 0:continue

            # Search for a common neighbour of two placed lights
            for n2 in neighbours:
                ni2 = n2[0]
                nj2 = n2[1]

                if n0 == n2 : continue
                if ni2 < 0 or nj2 < 0:continue

                y = grid[ni2][nj2]
                if y == 0:continue

                # Calculate the intersection of both neighbour lists
                inter = list(set(manual[x]) & set(manual[y]))

                # Place a common neighbour in the current position
                if len(inter) > 0:
                    grid[i][j] = list(inter)[0]
                    manual = removeFromManual(manual,placed, grid[i][j])
                    placed.append(grid[i][j])
                    could_place = True

                    # Add the next positions to the queue
                    if (i+1 < n) and ((i+1,j) not in front): front.append((i+1,j))
                    if (j+1 < n) and ((i,j+1) not in front): front.append((i,j+1))
                    break

            if could_place : break

        # Revisit the position later if no light could be placed
        if not could_place :
            front.append(coord)

    return grid


# ### Removing resolved connections
# 
# Whenever a light is placed, we remove connections
# between already placed lights from the manual.
# 
# This reduces the remaining possibilities and helps
# identify the next lights.

# In[ ]:


def removeFromManual(manual,placed,a):

    # Add the newly placed light
    placed.append(a)

    # Remove connections between already placed lights
    for x in placed:
        for y in placed:
            if y in manual[x]:
                manual[x].remove(y)

    return manual


# ### Reconstructing and saving the grid
# 
# We complete the manual and reconstruct the entire grid.
# 
# The requested position is printed, and the reconstructed
# grid is saved in a text file for further processing.

# In[13]:


# Complete the manual and reconstruct the grid
completed_manual = completeManual(manual)
grid = makeGrid(completed_manual)

# Print the light at the requested position
print(grid[20][20])

# Save the reconstructed grid to a text file
with open("gird4.txt", "w") as f:
    for row in grid:
        f.write(" ".join(map(str, row)) + "\n")


# ## Part 2
# 
# ### Finding specific lights
# 
# We load the previously reconstructed grid and iterate
# over all positions.
# 
# Whenever one of the requested lights is found,
# we print its row and column indices.

# In[17]:


grid = []

# Load the previously reconstructed grid
with open("gird4.txt", "r") as f:
    for line in f:
        row = list(map(int, line.split()))
        grid.append(row)

# Required coordinates of the reference lights
targets = {1: (47, 30), 2: (29, 59), 3: (56, 35)}

# Find the current positions of the relevant lights
positions = {}

for i, row in enumerate(grid):
    for j, element in enumerate(row):
        if element in [1, 2, 3, 2026]:
            positions[element] = (i, j)

# Test all eight possible orientations of the grid
for swap in [False, True]:
    for sx in [-1, 1]:
        for sy in [-1, 1]:
            oriented = {}

            for light, (i, j) in positions.items():
                if swap:
                    i, j = j, i

                oriented[light] = (sx*i, sy*j)

            # Calculate the translation using light 1
            dx = targets[1][0] - oriented[1][0]
            dy = targets[1][1] - oriented[1][1]

            # Check whether all reference lights match their coordinates
            if all(
                (oriented[k][0]+dx, oriented[k][1]+dy) == targets[k]
                for k in targets
            ):
                # Output the final coordinates of light 2026
                x, y = oriented[2026]
                print(f"{x+dx},{y+dy}")

