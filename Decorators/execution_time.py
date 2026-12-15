# =============================================================================
# DECORATOR: Measure the execution time of a function
# =============================================================================
# A decorator wraps an existing function and adds extra behavior without
# changing the function's original implementation.

from datetime import datetime
import time


# Decorator that measures how long a function takes to execute.
def exceution_time(func):
    """
    Add execution-time measurement to the decorated function.

    The wrapper preserves the original function's positional and keyword
    arguments and also returns the original function's result unchanged.

    Args:
        func (callable): Function to be timed.

    Returns:
        callable: Wrapper function that includes execution-time measurement.
    """
    def wrapper(*args, **kwargs):
        # Record the time immediately before calling the original function.
        start = datetime.now()

        # Call the original function with all supplied arguments.
        rresult = func(*args, **kwargs)

        # Record the time after the function finishes executing.
        end = datetime.now()

        # Calculate the elapsed duration.
        elapsed_time = end - start
        print(f'time taken: {elapsed_time}')

        # Preserve the original function's return value.
        return rresult

    # Return the wrapper so it replaces the original function.
    return wrapper


# The decorator applies exceution_time() to sum_two().
@exceution_time
def sum_two(a, b):
    """Add two numbers after a five-second delay for demonstration."""
    time.sleep(5)
    return a + b


# Calling sum_two() runs the wrapper and then prints the measured duration.
print(sum_two(2, 3))

