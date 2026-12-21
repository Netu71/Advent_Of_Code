#!/usr/bin/env python
# coding: utf-8

# # Day 10 - Icy Expanse
# 
# ## Part 1
# 
# The goal is to move every robot to a shelter using the minimum
# number of movement instructions.
# 
# We use breadth-first search (BFS) to find the shortest paths
# between the robots and their shelters.

# In[1]:


import sys
from collections import deque

# Get input path from command line or use default path
if "__file__" in globals() and len(sys.argv) > 1:
    input_path = sys.argv[1]
else:
    input_path = "input.txt"

with open(input_path, "r") as file:
    regions = file.read().strip().split("\n\n")


# ### Parse the input
# 
# First, we separate the input into individual regions.
# 
# For each region, we store the positions of all accessible tiles,
# robots and shelters using their x and y coordinates.

# In[2]:


def parse_region(region):
    paths = set()
    robots = []
    shelters = []

    for y, line in enumerate(region.splitlines()):
        for x, tile in enumerate(line):

            if tile != "#":
                paths.add((x, y))

            if tile == "@":
                robots.append((x, y))

            if tile == "S":
                shelters.append((x, y))

    return paths, tuple(robots), shelters


# ### Breadth-first search
# 
# We use BFS to calculate the shortest distance between every
# accessible tile and the nearest shelter.
# 
# Instead of starting the search at each robot individually,
# we start at the shelters and explore the region backwards.
# 
# The distances are stored in a dictionary.

# In[3]:


directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

def get_distances(paths, shelters):
    queue = deque()
    distances = {}

    # Start at the shelters
    for shelter in shelters:
        queue.append(shelter)
        distances[shelter] = 0

    while queue:
        x, y = queue.popleft()

        for dx, dy in directions:
            neighbor = (x + dx, y + dy)

            # Check if the neighbor is reachable and unvisited
            if neighbor in paths and neighbor not in distances:
                distances[neighbor] = distances[(x, y)] + 1
                queue.append(neighbor)

    return distances


# ### Calculate the result
# 
# For each region, we add the shortest distances between the robots
# and their shelters.
# 
# Finally, we multiply the results of all regions to obtain
# the solution for Part 1.

# In[4]:


def part1(regions):
    result = 1

    for region in regions:
        paths, robots, shelters = parse_region(region)
        distances = get_distances(paths, shelters)

        steps = 0

        for robot in robots:
            steps += distances[robot]

        result *= steps

    return result


print("Part 1:", part1(regions))


# ## Part 2
# 
# In Part 2, every movement instruction is sent to all robots
# at the same time.
# 
# If a robot cannot move in the given direction because of a wall,
# it remains at its current position.
# 
# We use A* search instead of BFS to reduce the number of states
# that need to be explored.

# ### Simulate robot movements
# 
# A state contains the current positions of all robots.
# 
# For each movement instruction, we calculate the new position
# of every robot.
# 
# If the new position is not accessible, the robot stays at
# its previous position.

# In[5]:


def move_robots(state, dx, dy, paths):
    new_state = []

    for x, y in state:
        next_position = (x + dx, y + dy)

        if next_position in paths:
            new_state.append(next_position)
        else:
            new_state.append((x, y))

    return tuple(new_state)


# ### A* search
# 
# A* search uses a priority queue to explore promising states first.
# 
# The priority consists of two values:
# 
# - The number of movement instructions already performed.
# - An estimation of the remaining number of instructions.
# 
# For our heuristic, we use the maximum remaining distance
# of any robot to its shelter.
# 
# The search ends when all robots have reached their shelters.

# In[6]:


from heapq import heappush, heappop


def broadcast_search(paths, robots, distances):
    queue = []
    visited = {robots: 0}

    remaining = max(distances[r] for r in robots)
    heappush(queue, (remaining, 0, robots))

    while queue:
        priority, steps, state = heappop(queue)

        # Ignore outdated states
        if steps != visited[state]:
            continue

        # Check if all robots reached their shelters
        if all(distances[r] == 0 for r in state):
            return steps

        for dx, dy in directions:
            new_state = move_robots(state, dx, dy, paths)
            new_steps = steps + 1

            # Check if the state is new or can be reached faster
            if new_state not in visited or new_steps < visited[new_state]:
                visited[new_state] = new_steps

                # Calculate the heuristic
                remaining = max(distances[r] for r in new_state)
                priority = new_steps + remaining

                heappush(queue, (priority, new_steps, new_state))

    raise ValueError("No solution found")


# ### Calculate the result
# 
# For each region, we use A* search to calculate the minimum
# number of shared movement instructions.
# 
# We multiply the results of all regions to obtain the
# solution for Part 2.

# In[7]:


def part2(regions):
    result = 1

    for region in regions:
        paths, robots, shelters = parse_region(region)
        distances = get_distances(paths, shelters)

        steps = broadcast_search(paths, robots, distances)
        result *= steps

    return result


print("Part 2:", part2(regions))

