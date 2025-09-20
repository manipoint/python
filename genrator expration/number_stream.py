# to print even numbe simply modify range(105) to range(0,105,2) and 
# for odd number range(1,105,2)
a = range(105)
b = (x for x in a)

# Print the first value from the generator
print(next(b))  # Output: 0

# Print the second value from the generator
print(next(b))  # Output: 1

# Print the third value from the generator
print(next(b))  # Output: 2

# And so on...
# if you want to print the rest of the values
for y in b:
    print(y)
    