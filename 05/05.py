#!/usr/bin/env python
# coding: utf-8

# ## **Part 1**

# The input contains a sequence of available calculator
# buttons separated by spaces.
# 
# We store the buttons in a list for later use.

# In[128]:


import re
import sys

# Use the provided input path when executed as a Python script
if "__file__" in globals() and len(sys.argv) > 1:
    input_path = sys.argv[1]
else:
    input_path = "input.txt"

# Read and extract the available buttons
with open(input_path, 'r') as file:
    buttons = file.read().strip()

buttons = buttons.split(' ')


# ### Implementing the calculator operations
# 
# Each button represents a specific operation on the
# current number.
# 
# We implement a separate function for each operation
# and check the four-digit limit where necessary.

# In[ ]:


# Append a digit to the current number
def appendA(A,x):
    r = str(x) + A
    if x == 0:
        return A
    if len(r)>4:
        return x
    return r


# Multiply the current number by A
def multiplyByA(A,x):
    A = int(A)
    x = int(x)
    r = str(A*x)
    if len(r)>4:
        return x
    return int(r)


# Divide the current number by A
def divideByA(A,x):
    A = int(A)
    x = int(x)
    return int(x/A)


# Replace every occurrence of digit A with digit B
def replaceAWithB(A,B,x):
    x = str(x)
    r = ''
    for i in range(len(x)):
        if x[i] == A:
            r += B
        else:
            r += x[i]
    return r


# Convert the current number to its octal representation
def replaceWithOct(x):
    x = int(x)
    r = str(oct(x)[2:])
    if len(r)>4:
        return x
    return int(r)


# Remove the last digit of the current number
def bksp(x):
    x = str(x)
    if len(x) == 1:
        return 0
    return x[:len(x)-1]


# ### Identifying button operations
# 
# We use regular expressions to identify the operation
# represented by each button.
# 
# Depending on the button type, we extract the required
# parameters and call the corresponding function.

# In[ ]:


def pressButton(button, x):
    match button:

        # Append a digit
        case _ if re.fullmatch(r"\[.\]" , button):
            A = button.split("[")[1].split("]")[0]
            return appendA(A,x)

        # Multiplication
        case _ if re.fullmatch(r"\[\*.+\]" , button):
            A = button.split("*")[1].split("]")[0]
            return multiplyByA(A,x)

        # Division
        case _ if re.fullmatch(r"\[\/.+\]" , button):
            A = button.split("/")[1].split("]")[0]
            return divideByA(A,x)

        # Replace one digit with another
        case _ if re.fullmatch(r"\[.\-\>.\]", button):
            A = button.split("-")[0].split("[")[1]
            B = button.split(">")[1].split("]")[0]
            return replaceAWithB(A,B,x)

        # Convert to octal
        case _ if re.fullmatch(r"\[oct\]" , button):
            return replaceWithOct(x)

        # Remove the last digit
        case _ if re.fullmatch(r"\[bksp\]", button):
            return bksp(x)

    print("invalid button")


# ### Exploring all combinations of up to three button presses
# 
# Starting from zero, we use three nested loops to test
# all possible button sequences with up to three presses.
# 
# We store every intermediate result to include numbers
# reachable with fewer than three button presses.

# In[ ]:


def getNumbers3(buttons):

    # Include the initial calculator state
    numbers = [0]

    # Explore all possible first button presses
    for b1 in buttons:
        x1 = 0
        x1 = pressButton(b1,x1)
        numbers.append(x1)

        # Explore all possible second button presses
        for b2 in buttons:
            x2 = x1
            x2 = pressButton(b2,x2)
            numbers.append(x2)

            # Explore all possible third button presses
            for b3 in buttons:
                x3 = x2
                x3 = pressButton(b3,x3)
                numbers.append(x3)

    return numbers


# In[ ]:


summ = 0
numbers = getNumbers3(buttons)

# Convert all results to integers and remove duplicates
numbers = [int(x) for x in numbers]
numbers = set(numbers)

# Calculate the sum of all unique reachable numbers
for n in numbers:
    summ += int(n)

print(summ)


# ## Part 2
# 
# ### Exploring all reachable numbers
# 
# Instead of limiting the search to three button presses,
# we now allow an arbitrary number of presses.
# 
# We use a depth-first search (DFS) to explore the reachable
# calculator states.
# 
# Previously discovered states are stored to avoid cycles
# and repeated exploration.
# 
# The search terminates once there are no unexplored
# states left.

# In[136]:


def getNumbersAny(buttons):

    # Initialize the stack and the list of discovered states
    toExplore = [0]
    seen = []

    # Continue until all reachable states have been explored
    while(len(toExplore) > 0):

        # Take the next state from the stack
        x = toExplore.pop()

        # Explore all states reachable by one button press
        for button in buttons:
            x1 = pressButton(button,x)

            # Skip previously discovered states
            if x1 in seen:continue

            # Store the new state for further exploration
            seen.append(x1)
            toExplore.append(x1)

    # Convert the results to integers and remove duplicates
    seen = [int(x) for x in seen]
    return set(seen)


# In[ ]:


summ = 0
numbers = getNumbersAny(buttons)

# Calculate the sum of all unique reachable numbers
for n in numbers:
    summ += int(n)

print(summ)

