#!/usr/bin/env python
# coding: utf-8

# ## **Part 1**

# Each line of the input represents a barcode.
# We store all barcodes in a list of strings.

# In[7]:


import sys

# Use the provided input path when executed as a Python script
if "__file__" in globals() and len(sys.argv) > 1:
    input_path = sys.argv[1]
else:
    input_path = "input.txt"

# Load all barcodes from the input file
with open(input_path, "r") as file:
    barcodes = [line.strip() for line in file]


# ### Finding the smallest period
# 
# For each barcode, we test possible period lengths in
# ascending order.
# 
# Unknown characters ("?") are reconstructed using known
# characters at corresponding positions in the barcode.
# 
# The resulting period is repeated until it reaches the
# length of the original barcode.
# 
# If the reconstructed barcode matches all known characters,
# we have found the smallest valid period.
# 
# Finally, we sum up the smallest periods of all barcodes.

# In[49]:


def get_period_sum(barcodes):
    period_sum = 0

    for barcode in barcodes:

        # Test all possible period lengths in ascending order
        for period_length in range(1, len(barcode)+1):
            period = ""

            # Construct a possible period
            for j in range(period_length):
                c = barcode[j]

                # Reconstruct unknown characters
                if c == '?':
                    default = 'r'

                    # Search corresponding positions for a known character
                    for k in range(j, len(barcode), period_length):
                        if barcode[k] != '?':
                            default = barcode[k]
                            break

                    period += default
                else:
                    period += c

            # Repeat the period until the original length is reached
            candidate = period

            while len(candidate) < len(barcode):
                candidate += candidate

            # Remove additional characters
            candidate = candidate[:len(barcode)]

            # Check whether the reconstructed barcode is valid
            if compare_strings(barcode, candidate):
                period_sum += period_length

                # Stop searching once the smallest valid period is found
                break

    return period_sum


def compare_strings(barcode, candidate):

    # Compare all known characters
    for j in range(len(barcode)):

        # Unknown characters can match any character
        if barcode[j] == '?':
            continue

        if barcode[j] != candidate[j]:
            return False

    return True


print(get_period_sum(barcodes))


# ## **Part2**

# ## Part 2
# 
# Instead of processing each barcode individually, we
# combine all barcodes into a single string.
# 
# We then reuse the algorithm from Part 1 to determine
# the smallest valid period of the combined barcode.

# In[56]:


# Combine all barcodes into a single barcode
combined_barcode = "".join(barcodes)

# Find the smallest valid period of the combined barcode
print(get_period_sum([combined_barcode]))

