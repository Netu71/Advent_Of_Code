#!/usr/bin/env python
# coding: utf-8

# ## Part 1
# 
# The input contains an initial seed string, a starting
# position and the length of the requested password.

# In[ ]:


import math
import sys

# Use the provided input path when executed as a Python script
if "__file__" in globals() and len(sys.argv) > 1:
    input_path = sys.argv[1]
else:
    input_path = "input.txt"

# Load the algorithm instructions
with open(input_path, 'r') as file:
    algorithm = [line.strip() for line in file]

# Extract the seed, starting position and password length
seed = algorithm[0].split(" ")[1]
start = int(algorithm[1].split(" ")[2])
lenght = int(algorithm[2].split(" ")[2])


# ### Building the string
# 
# Starting with the initial seed, we repeatedly extract
# substrings, reverse them and append them to the
# existing string.
# 
# With each iteration, the substring length increases.
# 
# This process continues until the required string length
# has been reached.

# In[ ]:


def buildString(seed,stop):
    i = 1
    seed_lenght = len(seed)

    # Append the first character of the seed
    seed += seed[0]

    # Extend the string until the required length is reached
    while seed_lenght < stop:

        # Extract and reverse the next substring
        temp = seed[i:i+i+1]
        temp = temp[::-1]

        # Append the reversed substring
        seed += temp
        seed_lenght += len(temp)

        # Increase the substring length
        i += 1

    return seed


# We generate the string up to the required position
# and extract the password using string slicing.
# 
# Since Python uses zero-based indexing, we subtract
# one from the given starting position.

# In[ ]:


# Generate the required portion of the string
string = buildString(seed,start+lenght)

# Extract the password
password = string[start-1:start+lenght-1]

print(password)


# ## Part 2
# 
# Generating the entire string is no longer practical
# because the starting position is extremely large.
# 
# Instead, we use the mathematical relationship between
# the number of iterations and the length of the generated
# string.
# 
# The total length can be calculated using triangular
# numbers.
# 
# This allows us to locate an earlier corresponding
# substring and reverse it to obtain the requested password.

# In[ ]:


def find_password_efficiently(seed, start, lenght):

    # Calculate the required number of iterations
    steps = math.ceil(-0.5 + math.sqrt(0.25 + 2*(start + lenght-len(seed))))

    # Calculate the total string length after these iterations
    final_lenght = int(0.5*(steps*(steps+1)) + len(seed))

    # Determine the corresponding earlier password position
    end_password = final_lenght-start-lenght
    begin_password_early = steps + end_password

    # Generate only the required earlier portion of the string
    string = buildString(seed, begin_password_early+lenght)

    # Extract and reverse the password
    password = string[begin_password_early: begin_password_early + lenght]
    print(password[::-1])


# In[55]:


# Find the password at the increased starting position
find_password_efficiently(seed,start + 100000000000000,lenght)

