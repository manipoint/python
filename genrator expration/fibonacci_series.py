def feb():
    """
    Generator function that yields the Fibonacci sequence.
    It uses an infinite loop to continuously yield the next number in the sequence.
    The sequence starts with 0 and 1.
    """
    f1, f2 = 0, 1  # Initialize variables 'f1' and 'f2' with the Fibonacci sequence's first two numbers
    while True:  # Loop indefinitely
        yield f1  # Yield the current value of 'f1' and pause execution of the function
        # print("value of f1 ",f1) 
        f1, f2 = f2, f1 + f2  # Update the values of 'f1' and 'f2' in a single line
for x in feb():
    print(x ," febonacci number")
    if x >100:
        break

 
    