
# moviesList =[]
# for i in range(3):
#     movie = input(f"please enter your three favorite movies enter {i+1} movie ")
#     moviesList.append(movie)   
#     print(moviesList) 

# Create an empty list to store the first set of numbers
list1 = []

# Prompt the user to enter 5 numbers/letters/string and store them in list1
for i in range(5):
    list1.append((input(f"Please enter something {i+1}: ")))

# Create a copy of list1
copy_of_list1 = list1.copy()

# Print the copy of list1
print(f"This is a copy of list1: {list1}")

copy_of_list1.reverse()

# Print the reversed copy of list1
print(f"This is the reverse copy of list1: {copy_of_list1}")

# Check if the two lists are palindromes by comparing their reversed copies
if list1 == copy_of_list1:
    print("They are palindromes!")
else:
    print("They are not palindromes.")
