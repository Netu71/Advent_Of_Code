#!/usr/bin/env python
# coding: utf-8

# ## **Part 1**

# We load the data.

# In[30]:


import sys

# Use the provided input path when executed as a Python script
if "__file__" in globals() and len(sys.argv) > 1:
    input_path = sys.argv[1]
else:
    input_path = "input.txt"

# Load the instructions from the input file
with open(input_path, 'r') as file:
    instruction = file.read().strip()


# A simple approach would be to have a finite dictioniary in which we 'walk' along until we hit the letter that wthe robot is instructed to go.
# while 'walking' we keep track of the steps we made and if we would get out ouf boundry we apply modulo 6 to get back to the begininng.

# In[31]:


#Define the dictionary
waypoints = {}
waypoints[0] = 'r'
waypoints[1] = 'o'
waypoints[2] = 'y'
waypoints[3] = 'g'
waypoints[4] = 'b'
waypoints[5] = 'v'

#the index where we curretnly are
index = 0
#the distance we travelled thus far
distance = 0

#for every instruction we keep on walkin until we hit the correct letter
for s in instruction:
    while True:
        distance += 1
        index = (index + 1) % 6
        if waypoints[index] == s:
            break

print(distance)


# ## **Part 2**

# Given a starting waypoint we would like to make the maximal distance of 6, that would put us in the waypoint dictioniary on the same color.
# We remove 1 one of these colors from our instruction string and repeat and add the distance we accumulated.
# If the color is already used up, we check for 6-1, 6-2, 6-3.... and so on.

# In[32]:


index = 0 # we start at 'r'
distance = 0
while len(instruction) > 0: # As long as we did not use up all of our instructions
    for i in range(6,0,-1): # First we check for the maximal distance then move down
        if waypoints[(index + i) % 6] in instruction: # if the maximal distance is in the instruction we can add it and remove it
            index = (index + i) % 6
            distance += i
            instruction = instruction.replace(waypoints[index],"",1)
            break
print(distance)   


# For some reason this code only works if I ran it with "Run All Cells" from the menu bar.

# In[ ]:




