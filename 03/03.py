#!/usr/bin/env python
# coding: utf-8

# ## **Part 1**

# The input consists of a two-dimensional grid.
# We store each line as a string and use the row and
# column indices to access individual positions.

# In[145]:


import sys

# Use the provided input path when executed as a Python script
if "__file__" in globals() and len(sys.argv) > 1:
    input_path = sys.argv[1]
else:
    input_path = "input.txt"

# Load the grid from the input file
with open(input_path, "r") as file:
    grid = [line.strip() for line in file]


# The basic idea is, we walk along the map and if we find a "#" than walk along the diagonal and the if we find another "#", we
# look up the corners of the square.

# In[146]:


squares = 0
n = len(grid[0])

# Iterate over all positions in the grid
for i in range(n):
    for j in range(n):
        if grid[i][j] == '#':
            walk = 1

            # Search for possible opposite corners along the diagonal
            while i + walk < n and j + walk < n:

                # Check whether all remaining corners contain a "#"
                if (grid[i+walk][j+walk] == '#'
                    and grid[i+walk][j] == '#'
                    and grid[i][j+walk] == '#'):
                    squares += 1

                # Increase the potential side length
                walk += 1

print(squares)


# ## **Part 2**

# Instead of searching only along the diagonal, we now
# consider pairs of "#" positions as potential adjacent
# corners of a square.
# 
# By rotating the vector between these two positions
# by 90 degrees, we calculate the remaining two corners.
# 
# If both corners are inside the grid and contain a "#",
# we count the square.

# In[147]:


squares = 0
n = len(grid)

# Iterate over all possible starting positions
for i in range(n):
    for j in range(n):
        if grid[i][j] == '#':

            # Search for a second corner of the square
            for i2 in range(i, n):
                for j2 in range(j+1, n):
                    if grid[i2][j2] == '#':

                        # Calculate the difference between both corners
                        idiff = i2 - i
                        jdiff = j2 - j

                        # Calculate the remaining corners by rotating
                        # the difference vector by 90 degrees
                        b_l_corner = [i+jdiff, j-idiff]
                        b_r_corner = [i2+jdiff, j2-idiff]

                        # Check whether both corners are inside the grid
                        if (i+jdiff < n and i2+jdiff < n
                            and j-idiff >= 0 and j2-idiff >= 0):

                            # Check whether both corners contain a "#"
                            if (grid[b_l_corner[0]][b_l_corner[1]] == '#'
                                and grid[b_r_corner[0]][b_r_corner[1]] == '#'):
                                squares += 1

print(squares)

