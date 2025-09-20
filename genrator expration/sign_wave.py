import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

def sign_wave():
    """
    Generates a generator that yields the plot of a sign wave.

    This function creates a sign wave plot using the numpy library. It uses the
    numpy.linspace function to create an array of 100 equally spaced points from
    0 to 14. It then iterates over the range of 1 to 10 and yields the plot of
    the sign wave at each iteration.

    Returns:
        A generator that yields the plot of the sign wave at each iteration.

    """
    x = np.linspace(0, 14, 100)
    print("Generated x values:", x)
    
    for i in range(1, 10):
        print(f"Iteration {i}: calculating sign wave with phase shift {i * 0.5} and amplitude {(7 - i)}")
        yield plt.plot(x, np.sin(x + i * 0.5) * (7 - i))

sns.set_theme()
sign_wave=sign_wave()
plt.show()

print(next(sign_wave))

