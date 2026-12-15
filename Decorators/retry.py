
# =============================================================================
# DECORATOR: Retry a function when it raises an exception
# =============================================================================
# This decorator calls a function multiple times if it fails. It waits briefly
# between attempts and re-raises the last exception after all attempts fail.

from functools import wraps
import time


# Configure the retry decorator with the maximum number of attempts.
def retry(attempt=3):
    """
    Create a decorator that retries a function after an exception occurs.

    Args:
        attempt (int): Maximum number of times to execute the function.

    Returns:
        callable: A decorator function that adds retry behavior.
    """

    # Accept the function that will receive retry behavior.
    def decorator(func):

        # Preserve the original function's name, docstring, and metadata.
        @wraps(func)
        def wrapper(*args, **kwargs):

            # Try the function repeatedly, starting with attempt number one.
            for i in range(attempt):
                try:
                    print(f"Attempt: {i + 1}")

                    # Call the original function with positional and keyword arguments.
                    return func(*args, **kwargs)

                except Exception as e:
                    print(f"Attempt {i + 1} failed: {e}")

                    # On the final attempt, do not retry or wait again.
                    if i == attempt - 1:
                        print("All attempts failed!")
                        raise

                    # Wait one second before making the next attempt.
                    time.sleep(1)

        return wrapper

    return decorator


# This function will use a maximum of four attempts.
@retry(4)
def fail():
    """Demonstrate the retry decorator by raising a division-by-zero error."""
    5 / 0


# Calling the decorated function starts the retry process.
fail()

