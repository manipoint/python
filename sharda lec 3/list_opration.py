marks = [67,97,89,30.5,69,86]

# Print a slice of the marks list, from index 2 up to but not including index 5
print("Slice of the list from index 2 to 5:", marks[2:5])

# Print the first 5 elements of the marks list (from index 0 up to but not including index 5)
print("First 5 elements of the list:", marks[:5])

# Print all elements of the marks list starting from index 2 to the end
print("Elements from index 2 to the end:", marks[2:])

# Print the last 3 elements of the marks list, excluding the last one (from index -3 up to but not including index -1)
print("Last 3 elements excluding the last one:", marks[-3:-1])

# Append a new element (99.9) to the end of the marks list
marks.append(99.9)

# Print the updated list after appending a new element
print("Updated list after appending 99.9:", marks[6])

# Sort the marks list in ascending order
marks.sort()
print("Sorted list in ascending order:", marks)

# Sort the marks list in descending order
marks.sort(reverse=True)
print("Sorted list in descending order:", marks)

# Reverse the order of the elements in the marks list
marks.reverse()
print("Reversed list:", marks)

# Insert a new element (76) at index 3 of the marks list
marks.insert(3,76)
print("Updated list after inserting 76 at index 3:", marks)

# Remove the first occurrence of the element (76) from the marks list
marks.remove(76)
print("Updated list after removing 76:", marks)

# Remove the element at index 4 from the marks list
marks.pop(4)
print("Updated list after removing at index 4 and 89 will be removed:", marks)
# Remove all elements from the marks list
marks.clear()
print("List after clearing all elements:", marks)

