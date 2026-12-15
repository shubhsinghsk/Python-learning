# Python Decorators: Beginner to Interview-Ready Notes

## 1. Why do we need decorators?

Imagine an application with several functions:

``` python
def create_user():
    print("Creating user")

def update_user():
    print("Updating user")

def delete_user():
    print("Deleting user")
```

Suppose every function needs logging before and after execution. Adding
the same logging code to every function creates duplication and mixes
cross-cutting concerns with business logic.

A decorator lets us add or change behavior around a function without
rewriting its business logic.

Common uses include logging, authentication, execution-time measurement,
caching, retries, validation, and monitoring.

## 2. Foundation: functions are first-class objects

In Python, functions are objects. You can assign them to variables, pass
them as arguments, and return them from other functions.

### Assign a function to a variable

``` python
def greet():
    print("Hello Python")

x = greet
x()
```

Output:

``` text
Hello Python
```

`x = greet` assigns the function object. It does not call the function
because there are no parentheses.

### Pass a function as an argument

``` python
def greet():
    print("Hello Python")

def execute(func):
    func()

execute(greet)
```

Output:

``` text
Hello Python
```

### Return a function

``` python
def outer():
    def inner():
        print("I am the inner function")

    return inner

result = outer()
result()
```

Output:

``` text
I am the inner function
```

These ideas are the foundation of decorators.

## 3. Build your first decorator

A decorator is a callable that takes another callable and returns a
callable, commonly one that adds behavior around the original.

``` python
def my_decorator(func):

    def wrapper():
        print("Something before execution")
        func()
        print("Something after execution")

    return wrapper


def greet():
    print("Hello Python")


decorated_greet = my_decorator(greet)
decorated_greet()
```

Output:

``` text
Something before execution
Hello Python
Something after execution
```

### Execution steps

1.  `greet` is passed to `my_decorator`.
2.  The parameter `func` refers to `greet`.
3.  The nested `wrapper` function is created.
4.  `wrapper` is returned.
5.  `decorated_greet` refers to the returned wrapper.
6.  Calling `decorated_greet()` executes the wrapper.
7.  The wrapper runs extra behavior and then calls the original
    function.

The wrapper is also a closure: it retains access to `func` from the
enclosing scope after `my_decorator` returns.

## 4. The `@` decorator syntax

Instead of writing:

``` python
def greet():
    print("Hello Python")

greet = my_decorator(greet)
greet()
```

You can write:

``` python
@my_decorator
def greet():
    print("Hello Python")

greet()
```

These are equivalent. The decorator syntax rebinds the function name to
the result of applying the decorator.

Conceptually:

``` python
def greet():
    print("Hello Python")

greet = my_decorator(greet)
```

Important: `@` syntax is syntactic sugar. The decorator is applied when
the decorated function is defined, not each time the function is called.

## 5. Decorators that accept function arguments

A basic wrapper such as `def wrapper():` only supports calling the
original function with no arguments.

For a general-purpose decorator, use `*args` and `**kwargs`:

``` python
def my_decorator(func):

    def wrapper(*args, **kwargs):
        print("Execution started")

        result = func(*args, **kwargs)

        print("Execution completed")

        return result

    return wrapper


@my_decorator
def add(a, b):
    return a + b


print(add(10, 20))
```

Output:

``` text
Execution started
Execution completed
30
```

  -----------------------------------------------------------------------
  Syntax                              Meaning
  ----------------------------------- -----------------------------------
  `*args`                             Collects positional arguments into
                                      a tuple

  `**kwargs`                          Collects keyword arguments into a
                                      dictionary

  `func(*args, **kwargs)`             Forwards both kinds of arguments to
                                      the original function

  `return result`                     Preserves the original function's
                                      return value
  -----------------------------------------------------------------------

### Common mistake: `*kwargs` vs `**kwargs`

Incorrect:

``` python
result = func(*args, *kwargs)
```

Correct:

``` python
result = func(*args, **kwargs)
```

A single `*` unpacks an iterable as positional arguments. Two `**`
unpack a mapping as keyword arguments.

Example:

``` python
def sum_two(a, b, c=0):
    return a + b + c

args = (10,)
kwargs = {"b": 20, "c": 30}

print(sum_two(*args, **kwargs))  # 60
```

## 6. Preserve the original return value

A wrapper should usually return the result of the original function.

Incorrect:

``` python
def decorator(func):
    def wrapper(*args, **kwargs):
        func(*args, **kwargs)
    return wrapper
```

This wrapper implicitly returns `None`, even if the original function
returns a value.

Correct:

``` python
def decorator(func):
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        return result
    return wrapper
```

If the decorator is intended to return the original function's result,
preserve it.

## 7. Practical example: execution-time decorator

Use `time.perf_counter()` to measure elapsed time:

``` python
import time
from functools import wraps

def execution_time(func):

    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        end = time.perf_counter()

        print(f"Execution time: {end - start:.4f} seconds")
        return result

    return wrapper


@execution_time
def calculate_sum():
    return sum(range(1_000_000))


print(calculate_sum())
```

Possible uses include measuring API processing time, finding slow
database operations, monitoring expensive computations, and performance
debugging.

This simple version prints timing only when the function succeeds. Use
`try/finally` if timing must be recorded even when the function raises
an exception.

## 8. `functools.wraps`: preserve function metadata

Without `wraps`, the decorated function's name and documentation may
appear to belong to the wrapper:

``` python
def my_decorator(func):
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper


@my_decorator
def greet():
    """This function greets the user."""
    print("Hello")


print(greet.__name__)  # wrapper
print(greet.__doc__)   # None
```

Use `functools.wraps`:

``` python
from functools import wraps

def my_decorator(func):

    @wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)

    return wrapper


@my_decorator
def greet():
    """This function greets the user."""
    print("Hello")


print(greet.__name__)  # greet
print(greet.__doc__)   # This function greets the user.
```

`@wraps(func)` copies important metadata from the original function and
sets `__wrapped__`, which helps introspection tools find the original
callable.

For production decorators, using `@wraps(func)` is generally a good
practice.

## 9. Decorators with their own arguments

Sometimes the decorator itself needs configuration:

``` python
@custom_message("Welcome to Python")
def greet():
    print("Hello Shubham")
```

This pattern normally needs three nested functions:

``` python
from functools import wraps

def custom_message(message):

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):
            print(message)
            return func(*args, **kwargs)

        return wrapper

    return decorator


@custom_message("Welcome to Python")
def greet():
    print("Hello Shubham")


greet()
```

Output:

``` text
Welcome to Python
Hello Shubham
```

  -----------------------------------------------------------------------
  Function                            Responsibility
  ----------------------------------- -----------------------------------
  `custom_message(message)`           Receives decorator configuration

  `decorator(func)`                   Receives the original function

  `wrapper(*args, **kwargs)`          Adds behavior and calls the
                                      original function
  -----------------------------------------------------------------------

The syntax is equivalent to:

``` python
greet = custom_message("Welcome to Python")(greet)
```

First create a configured decorator, then apply it to the function.

## 10. Multiple decorators on one function

Python supports stacking decorators:

``` python
def decorator1(func):
    def wrapper():
        print("Decorator 1 - Before")
        func()
        print("Decorator 1 - After")
    return wrapper


def decorator2(func):
    def wrapper():
        print("Decorator 2 - Before")
        func()
        print("Decorator 2 - After")
    return wrapper


@decorator1
@decorator2
def greet():
    print("Hello Python")


greet()
```

Output:

``` text
Decorator 1 - Before
Decorator 2 - Before
Hello Python
Decorator 2 - After
Decorator 1 - After
```

Decorators are applied from bottom to top. This:

``` python
@decorator1
@decorator2
def greet():
    print("Hello Python")
```

is equivalent to:

``` python
greet = decorator1(decorator2(greet))
```

The first decorator written is the outermost wrapper during execution.

## 11. Real-world backend example: authentication

A simplified authentication decorator:

``` python
from functools import wraps

def login_required(func):

    @wraps(func)
    def wrapper(user, *args, **kwargs):

        if not user.get("is_authenticated"):
            return "Access denied"

        return func(user, *args, **kwargs)

    return wrapper


@login_required
def dashboard(user):
    return f"Welcome {user['name']}"


user = {
    "name": "Shubham",
    "is_authenticated": True
}

print(dashboard(user))
```

Output:

``` text
Welcome Shubham
```

In a real Flask application, authentication decorators commonly inspect
the current request's authenticated user rather than requiring a
manually passed dictionary. Authentication and authorization checks
should use the framework's security mechanisms.

## 12. Real-world backend example: retry decorator

A retry decorator can retry an operation after a transient failure:

``` python
import time
from functools import wraps

def retry(max_attempts):

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):

            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)

                except Exception:
                    if attempt == max_attempts - 1:
                        raise

                    time.sleep(1)

        return wrapper

    return decorator


@retry(3)
def connect_service():
    print("Connecting...")
    return "Connected"


print(connect_service())
```

Production considerations:

-   Catch specific transient exceptions rather than every `Exception`.
-   Use exponential backoff and possibly jitter.
-   Set appropriate timeouts.
-   Avoid retrying non-idempotent operations blindly, because retries
    can cause duplicate side effects.
-   Consider logging each failed attempt.

## 13. Decorators and closures: how are they related?

A closure retains access to variables from its enclosing scope.

A decorator takes a callable and returns a callable, often a wrapper.

In this pattern:

``` python
def decorator(func):

    def wrapper(*args, **kwargs):
        print("Before")
        result = func(*args, **kwargs)
        print("After")
        return result

    return wrapper
```

-   `wrapper` is a nested function.
-   `func` is defined in the enclosing scope.
-   `wrapper` retains access to `func`.
-   The returned wrapper can call the original function later.

Therefore, the wrapper is a closure.

Not every decorator must be implemented using a closure. Decorators can
also be implemented using classes with `__call__`.

## 14. Common mistakes and best practices

1.  **Forgetting `return wrapper`.** Without it, the decorator usually
    returns `None` instead of a callable wrapper.
2.  **Forgetting `**kwargs`.** The wrapper may fail when the original
    function is called with keyword arguments.
3.  **Using `*kwargs` instead of `**kwargs`.** Use two stars to unpack
    keyword arguments.
4.  **Forgetting to return the original result.** The decorated function
    may unexpectedly return `None`.
5.  **Forgetting `@wraps(func)`.** Function metadata and introspection
    can become misleading.
6.  **Changing behavior unintentionally.** Preserve arguments, return
    values, and exceptions unless intentionally designed otherwise.
7.  **Ignoring exceptions.** Code after `func()` will not run if it
    raises. Use `try/finally` when cleanup or timing must happen
    regardless.
8.  **Ignoring async functions.** A normal wrapper calling an async
    function receives a coroutine. Async functions generally need an
    `async def` wrapper and `await func(...)`.

### Exception-safe timing example

``` python
import time
from functools import wraps

def execution_time(func):

    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()

        try:
            return func(*args, **kwargs)
        finally:
            elapsed = time.perf_counter() - start
            print(f"Execution time: {elapsed:.4f} seconds")

    return wrapper
```

### Async decorator pattern

``` python
from functools import wraps

def log_async(func):

    @wraps(func)
    async def wrapper(*args, **kwargs):
        print("Execution started")
        try:
            return await func(*args, **kwargs)
        finally:
            print("Execution completed")

    return wrapper
```

This pattern is for decorating async functions. It should not be applied
indiscriminately to regular synchronous functions.

## 15. Top decorator interview questions and answers

### Q1. What is a decorator in Python?

A decorator is a callable that takes another callable and returns a
callable, commonly to extend or modify its behavior without changing the
original function's business logic.

### Q2. Why do we use decorators?

To reuse cross-cutting behavior such as logging, authentication,
caching, retries, validation, and performance monitoring.

### Q3. What is the `@` syntax?

It is syntactic sugar for applying a decorator and rebinding the
function name to the returned callable. `@deco` is equivalent to
`function = deco(function)`.

### Q4. Why do we use `*args` and `**kwargs` in wrappers?

They allow a wrapper to accept and forward arbitrary positional and
keyword arguments to the original function.

### Q5. Why do we use `functools.wraps`?

It preserves important metadata from the original function and sets the
`__wrapped__` attribute, improving debugging and introspection.

### Q6. How do you pass arguments to a decorator?

Use a decorator factory, which returns the actual decorator. This
commonly involves three nested functions: configuration, decorator, and
wrapper.

### Q7. In what order are multiple decorators applied?

From bottom to top. `@A` above `@B` is equivalent to `f = A(B(f))`.

### Q8. How are decorators related to closures?

A wrapper commonly uses a variable from its enclosing decorator
function, such as `func`. The wrapper retains access to that variable,
making it a closure.

### Q9. Can decorators be implemented using classes?

Yes. A class can implement `__init__` to accept the original function
and `__call__` to make its instances callable.

### Q10. What happens if a wrapper does not return the original function's result?

The decorated function may return `None`, even if the original function
returned a useful value.

### Q11. How do you decorate an async function?

Use an `async def` wrapper and `await func(*args, **kwargs)` to await
the original coroutine.

### Q12. When would you use a decorator in a backend application?

For reusable concerns such as authentication, authorization, logging,
timing, retries, caching, and request validation.

## 16. Interview practice: predict the output

Try each question before running the code.

### Practice 1: Basic decorator

``` python
def deco(func):
    def wrapper():
        print("Before")
        func()
    return wrapper

@deco
def hello():
    print("Hello")

hello()
```

**Answer:**

``` text
Before
Hello
```

Reason: The wrapper prints first and then calls the original function.

### Practice 2: Equivalent decorator syntax

``` python
@deco
def greet():
    pass
```

**Answer:**

``` python
greet = deco(greet)
```

Reason: Decorator syntax applies the decorator and rebinds the function
name.

### Practice 3: Metadata without wraps

``` python
def deco(func):
    def wrapper():
        return func()
    return wrapper

@deco
def greet():
    """Greeting function"""
    pass

print(greet.__name__)
```

**Answer:** `wrapper`

Reason: The decorated name refers to the wrapper, and metadata was not
preserved.

### Practice 4: Multiple decorators

``` python
@A
@B
def f():
    print("Hello")
```

**Answer:** Equivalent to `f = A(B(f))`.

Reason: The bottom decorator is applied first.

### Practice 5: Missing argument support

``` python
def deco(func):
    def wrapper():
        return func()
    return wrapper

@deco
def add(a, b):
    return a + b

print(add(2, 3))
```

**Answer:** `TypeError`

Reason: The wrapper accepts no arguments, but `add` is called with two.

## 17. Quick revision cheat sheet

  -----------------------------------------------------------------------
  Concept                             Remember
  ----------------------------------- -----------------------------------
  Decorator                           Callable that extends or modifies
                                      another callable

  `@` syntax                          Syntactic sugar for applying a
                                      decorator

  `func`                              Reference to the original callable

  `wrapper`                           Function that adds behavior around
                                      the original

  `*args`                             Collects positional arguments

  `**kwargs`                          Collects keyword arguments

  `return result`                     Preserves the original result

  `@wraps(func)`                      Preserves metadata

  Three nested functions              Common pattern for decorators with
                                      arguments

  Multiple decorators                 Applied bottom to top

  Closure                             Common mechanism used by
                                      function-based decorators

  `__call__`                          Makes a class instance callable
  -----------------------------------------------------------------------

## 18. Recommended learning sequence

After mastering basic decorators, study these topics in order:

1.  **Advanced decorators:** Class-based decorators, decorator
    factories, and decorator composition.
2.  **Generators and iterators:** `yield`, lazy evaluation, and the
    iteration protocol.
3.  **Python memory management:** References, garbage collection,
    reference counting, and object lifetime.
4.  **GIL, threading, and multiprocessing:** Understand Python
    concurrency for backend engineering.

### Final practice checklist

-   [ ] A logging decorator that works with positional and keyword
    arguments.
-   [ ] A timing decorator that preserves the return value and records
    time even on exceptions.
-   [ ] A configurable decorator such as `@retry(3)`.
-   [ ] A decorator that preserves metadata using `functools.wraps`.
-   [ ] Two stacked decorators and explain their execution order.
-   [ ] An async-compatible decorator.

### 30-second interview explanation

"A decorator in Python is a callable that takes another callable and
returns a callable, usually to extend its behavior without modifying its
original implementation. It is commonly implemented using nested
functions and closures. The `@` syntax is syntactic sugar for applying a
decorator. In practical applications, decorators are useful for logging,
authentication, caching, retries, and performance monitoring. For
general-purpose decorators, I use `*args`, `**kwargs`, and
`functools.wraps` to preserve argument handling and function metadata."
