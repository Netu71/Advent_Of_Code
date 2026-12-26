#!/usr/bin/env python
# coding: utf-8

# ## **Part 1**

# First we Load the Data

# In[9]:


import sys

# Use the provided input path when executed as a Python script
if "__file__" in globals() and len(sys.argv) > 1:
    input_path = sys.argv[1]
else:
    input_path = "list.txt"

# Load the numbers from the input file
with open(input_path, "r") as file:
    liste = [int(line.strip()) for line in file]


# The basic idea is, we iterate the list and add the number and the amount we have seen it before to a dict, and then we pick the max of the dict.

# In[26]:


count = {}
for i in liste: # iterate the list
    if i in count:
        count[i] = count[i] + 1 # seen the number before
    else:
        count[i] = 0 # have not seen the number before
result = []
for i in range(3):
    max_key = max(count,key=count.get) # get the most seen number
    n = count[max_key]
    result.append(max_key)
    count.pop(max_key,None) # pop it to find the 2nd most seen after that
print(result[0] * result[1] * result[2])


# ## **Part 2**

# We proceed as before, but this time we pick the min.

# In[27]:


result = []
for i in range(3):
    max_key = min(count,key=count.get) # get the most seen number
    n = count[max_key]
    result.append(max_key)
    count.pop(max_key,None) # pop it to find the 2nd most seen after that
print(result[0] * result[1] * result[2])

