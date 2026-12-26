#!/usr/bin/env python
# coding: utf-8

# ## **Part 1**
# 
# The input contains instructions describing the coordinates
# of different points and their relationships.
# 
# We load each instruction into a list of strings.

# In[39]:


import math
import sympy as sp
import sys

# Use the provided input path when executed as a Python script
if "__file__" in globals() and len(sys.argv) > 1:
    input_path = sys.argv[1]
else:
    input_path = "input.txt"

# Load the instructions from the input file
with open(input_path, 'r') as file:
    inst_book = [line.strip() for line in file]


# ## Recursive approach
# 
# The coordinates of a point can be determined directly
# or through its relationship with other points.
# 
# If a point depends on other points, we recursively
# calculate their coordinates first.
# 
# Three different types of instructions are supported:
# 
# - Absolute coordinates
# - Midpoints between two points
# - Relative coordinates using an offset

# In[ ]:


def getCoord(seeking,inst_book):
    inst = ""

    # Search for the instruction describing the requested point
    for i in inst_book:
        if i.split(" ")[0] == seeking:
            inst = i

    inst = inst.split(" ")

    # Return directly specified coordinates
    if "at" in inst:
        inst = inst[3].split(",")
        return float(inst[0]), float(inst[1])

    # Recursively calculate the midpoint between two points
    if "between" in inst:
        a = getCoord(inst[3], inst_book)
        b = getCoord(inst[5], inst_book)
        c = [0,0]

        # Calculate the x-coordinate of the midpoint
        if a[0] < b[0]:
            c[0] = a[0] + (b[0]-a[0]) * 0.5
        else:
            c[0] = b[0] + (a[0]-b[0]) * 0.5

        # Calculate the y-coordinate of the midpoint
        if a[1] < b[1]:
            c[1] = a[1] + (b[1]-a[1]) * 0.5
        else:
            c[1] = b[1] + (a[1]-b[1]) * 0.5

        return c

    # Calculate coordinates relative to another point
    if "from" in inst:
        a = getCoord(inst[4], inst_book)
        delta = (int(inst[2].split(",")[0]),int(inst[2].split(",")[1]))
        return add(a,delta)


# ### Helper functions
# 
# These functions provide basic coordinate operations,
# including addition, absolute component-wise differences
# and scalar multiplication.

# In[ ]:


# Add two coordinate vectors
def add(a,b):
    return tuple(x + y for x, y in zip(a, b))


# Calculate the absolute component-wise difference
def sub(a,b):
    return tuple(abs(x - y) for x, y in zip(a, b))


# Multiply a coordinate vector by a scalar
def mult(a, factor):
    return tuple(x * factor for x in a)


# Instead of recursively evaluating dependencies,
# we represent each point using two symbolic variables
# for its x- and y-coordinates.
# 
# Each instruction is translated into two linear equations.
# 
# After processing all instructions, we solve the resulting
# system of equations using SymPy.

# In[ ]:


def solve(inst_book):
    equations = []

    # Convert every instruction into linear equations
    for inst in inst_book:
        inst = inst.split(" ")

        # Create equations for absolute coordinates
        if "at" in inst:
            coord = inst[3].split(",")
            xA,yA = sp.symbols("x" + inst[0] + " y" + inst[0])

            eq1 = sp.Eq(xA, int(coord[0]))
            eq2 = sp.Eq(yA, int(coord[1]))

            equations.append(eq1)
            equations.append(eq2)

        # Create equations describing the midpoint of two points
        if "between" in inst:
            xA,yA = sp.symbols("x" + inst[0] + " y" + inst[0])
            xB,yB = sp.symbols("x" + inst[3] + " y" + inst[3])
            xC,yC = sp.symbols("x" + inst[5] + " y" + inst[5])

            eq1 = sp.Eq(xA, (xB + xC) / 2)
            eq2 = sp.Eq(yA, (yB + yC) / 2)

            equations.append(eq1)
            equations.append(eq2)

        # Create equations describing relative coordinates
        if "from" in inst:
            xA,yA = sp.symbols("x" + inst[0] + " y" + inst[0])
            xB,yB = sp.symbols("x" + inst[4] + " y" + inst[4])

            deltaX = int(inst[2].split(",")[0])
            deltaY = int(inst[2].split(",")[1])

            eq1 = sp.Eq(xA,xB+deltaX)
            eq2 = sp.Eq(yA,yB+deltaY)

            equations.append(eq1)
            equations.append(eq2)

    # Solve the complete system of equations
    return sp.solve(equations)


# After solving the system of equations, we extract
# the x- and y-coordinates of the requested point.

# In[46]:


# Solve the system of equations
solution = solve(inst_book)

# Extract the coordinates of the shovel
x = solution[sp.Symbol("xSHOVEL")]
y = solution[sp.Symbol("ySHOVEL")]

print(f"{x},{y}")


# ## Part 2
# 
# We reuse the previously solved system of equations
# to determine the coordinates of point X.

# In[ ]:


# Extract the coordinates of point X
x = solution[sp.Symbol("xX")]
y = solution[sp.Symbol("yX")]

print(f"{x},{y}")

