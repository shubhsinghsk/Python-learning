# Python Closures: Beginner to Interview-Ready Notes

## 1. What is a nested function?

A **nested function** is a function defined inside another function.

``` python
def outer():
    print("I am the outer function")

    def inner():
        print("I am the inner function")

    inner()

outer()
```

Output:

``` text
I am the outer function
I am the inner function
```

The `inner()` function is defined inside `outer()`. In this example,
`outer()` calls `inner()` directly.

## 2. How does an inner function access an outer variable?

``` python
def outer():
    message = "Hello Python"

    def inner():
        print(message)

    inner()

outer()
```

Output:

``` text
Hello Python
```

`message` is not local to `inner()`. Python finds it in the enclosing
function's scope.

This is explained by Python's **LEGB rule**:

  Scope   Meaning     Where Python looks
  ------- ----------- --------------------------------
  L       Local       Inside the current function
  E       Enclosing   In enclosing function scopes
  G       Global      At module level
  B       Built-in    In Python's built-in namespace

Python searches in this order: Local → Enclosing → Global → Built-in.

## 3. From nested function to closure

Consider this version:

``` python
def outer():
    message = "Hello Python"

    def inner():
        print(message)

    return inner

result = outer()
result()
```

Output:

``` text
Hello Python
```

Notice the difference:

-   `return inner` returns the function object. It does not execute it.
-   `result = outer()` calls `outer()` and stores the returned inner
    function.
-   `result()` calls that inner function later.
-   Even though `outer()` has finished, `inner()` can still access
    `message`.

This retained access is the key idea behind a closure.

## 4. Definition of a closure

A **closure** is a function that retains access to variables from its
enclosing scope, even after the enclosing function has finished
executing.

A common way to create one is:

1.  Define an inner function inside an outer function.
2.  Use an outer function's variable inside the inner function.
3.  Return the inner function (or otherwise keep it alive).

In simple terms: **a closure is a function that carries access to the
surrounding variables it needs.**

Python retains the necessary referenced variables in closure cells. It
does not mean that the entire outer function or all of its local
variables are kept alive.

## 5. Visualising the execution

For this code:

``` python
def outer():
    message = "Hello Python"

    def inner():
        print(message)

    return inner

result = outer()
result()
```

The sequence is:

1.  `outer()` starts.
2.  Python creates `message`.
3.  Python creates `inner()`, which refers to `message`.
4.  `outer()` returns `inner`.
5.  `outer()` finishes.
6.  `result()` calls the returned function.
7.  `inner()` accesses the retained `message` value and prints it.

## 6. Inspecting a closure

Python provides attributes that let us inspect closure information.

``` python
def outer():
    message = "Hello Python"

    def inner():
        print(message)

    return inner

result = outer()

print(result.__closure__)
print(result.__closure__[0].cell_contents)
print(result.__code__.co_freevars)
```

Typical output (memory addresses vary):

``` text
(<cell at ...: str object at ...>,)
Hello Python
('message',)
```

Important attributes:

  -----------------------------------------------------------------------
  Attribute                           Purpose
  ----------------------------------- -----------------------------------
  `function.__closure__`              Tuple of closure cells, or `None`
                                      if there are no closure cells

  `cell.cell_contents`                Value stored in a particular
                                      closure cell

  `function.__code__.co_freevars`     Names of free variables referenced
                                      by the function
  -----------------------------------------------------------------------

A **free variable** is a variable used by a function but defined outside
that function, such as `message` in `inner()`.

## 7. Practical example: counter using a closure

A closure can maintain state between function calls without using a
global variable.

``` python
def outer():
    count = 0

    def counter():
        nonlocal count
        count += 1
        print(count)

    return counter

my_counter = outer()

my_counter()
my_counter()
my_counter()
```

Output:

``` text
1
2
3
```

### What does `nonlocal` do?

`nonlocal` tells Python that an assignment refers to a variable in the
nearest enclosing function scope, rather than creating a new local
variable.

Without `nonlocal`:

``` python
def outer():
    count = 0

    def inner():
        count += 1

    return inner

f = outer()
f()
```

This raises `UnboundLocalError`. Because `inner()` assigns to `count`,
Python treats `count` as local to `inner()`. The function then tries to
read that local variable before it has been assigned.

Correct version:

``` python
def outer():
    count = 0

    def inner():
        nonlocal count
        count += 1
        return count

    return inner

f = outer()
print(f())  # 1
print(f())  # 2
```

### Independent closure state

Every call to `outer()` creates a new local `count` binding.

``` python
counter1 = outer()
counter2 = outer()

counter1()
counter1()
counter2()
counter1()
counter2()
```

Output:

``` text
1
2
1
3
2
```

`counter1` and `counter2` have independent state because they were
created by separate calls to `outer()`.

## 8. Practical example: configurable multiplier

A closure can remember configuration supplied when it is created.

``` python
def multiplier(n):
    def multiply(x):
        return x * n

    return multiply

double = multiplier(2)
triple = multiplier(3)

print(double(10))  # 20
print(triple(10))  # 30
```

`double` retains access to `n = 2`, while `triple` retains access to
`n = 3`.

## 9. Practical example: data hiding

A closure can keep state in an enclosing scope and expose only selected
operations.

``` python
def bank_account(initial_balance):
    balance = initial_balance

    def deposit(amount):
        nonlocal balance
        balance += amount
        return balance

    return deposit

account = bank_account(1000)

print(account(500))  # 1500
print(account(200))  # 1700
```

The `balance` name is not exposed as an ordinary attribute on the
returned function. This is a simple form of encapsulation, not a
complete security boundary.

## 10. Closures and decorators

Decorators are commonly implemented using closures.

``` python
def log(func):
    def wrapper(*args, **kwargs):
        print("Execution started")
        result = func(*args, **kwargs)
        print("Execution completed")
        return result

    return wrapper

@log
def sum_two(a, b):
    return a + b

print(sum_two(2, 3))
```

Output:

``` text
Execution started
Execution completed
5
```

Why is `wrapper` a closure?

-   `wrapper` is nested inside `log`.
-   `wrapper` uses `func`, which belongs to the enclosing scope.
-   `log` returns `wrapper`.
-   The returned wrapper retains access to `func`.

The decorator syntax:

``` python
@log
def sum_two(a, b):
    return a + b
```

is equivalent to:

``` python
def sum_two(a, b):
    return a + b

sum_two = log(sum_two)
```

A decorator is not the same thing as a closure. A decorator is a
callable that takes another callable and returns or replaces it; a
closure is one common technique used to implement decorators.

## 11. Late binding: a common interview trap

Consider:

``` python
functions = []

for i in range(3):
    def inner():
        print(i)

    functions.append(inner)

for func in functions:
    func()
```

Output:

``` text
2
2
2
```

Why?

The functions refer to the same enclosing `i` variable. They do not
automatically capture a separate snapshot of its value at the time each
function is created. When the functions are called, the loop has
finished and `i` is `2`.

This is called **late binding**.

### Fix using a default argument

``` python
functions = []

for i in range(3):
    def inner(i=i):
        print(i)

    functions.append(inner)

for func in functions:
    func()
```

Output:

``` text
0
1
2
```

Default argument expressions are evaluated when the function is defined.
Each function therefore gets its own default value for `i`.

A lambda version has the same issue and the same common fix:

``` python
functions = [lambda i=i: i for i in range(3)]
print([func() for func in functions])
```

Output:

``` text
[0, 1, 2]
```

## 12. `global` vs `nonlocal`

  -----------------------------------------------------------------------
  Keyword                 Refers to               Typical use
  ----------------------- ----------------------- -----------------------
  `global`                A module-level name     Rebind a global
                                                  variable from inside a
                                                  function

  `nonlocal`              A name in an enclosing  Rebind a variable from
                          function scope          a nested function
  -----------------------------------------------------------------------

Example:

``` python
x = 10

def outer():
    y = 20

    def inner():
        global x
        nonlocal y

        x = 100
        y = 200

    inner()
    print(y)

outer()
print(x)
```

Output:

``` text
200
100
```

Remember: `global` and `nonlocal` control where a name is bound. They
are not themselves closures.

## 13. Closure vs class

Both closures and classes can maintain state.

### Using a closure

``` python
def counter():
    count = 0

    def increment():
        nonlocal count
        count += 1
        return count

    return increment

c = counter()
print(c())  # 1
print(c())  # 2
```

### Using a class

``` python
class Counter:
    def __init__(self):
        self.count = 0

    def increment(self):
        self.count += 1
        return self.count

c = Counter()
print(c.increment())  # 1
print(c.increment())  # 2
```

  -----------------------------------------------------------------------
  Closure                             Class
  ----------------------------------- -----------------------------------
  Retains state in enclosing          Retains state in instance
  variables                           attributes

  Useful for a small function with    Useful for related state and
  private state                       multiple methods

  Often concise for one or two        Offers an explicit object structure
  operations                          

  Returns a function in common        Creates an object instance
  patterns                            
  -----------------------------------------------------------------------

**Interview answer:** Use a closure when a small function needs to
retain some state without requiring a full object structure. Use a class
when the state and behavior are more complex or need multiple methods
and a clear object interface.

## 14. Common mistakes and things to remember

1.  **Returning a function is not the same as calling it.**
    -   `return inner` returns the function object.
    -   `return inner()` calls it and returns its result.
2.  **A closure does not automatically copy a variable's value.**
    -   It retains access to the enclosing variable binding.
    -   This explains late-binding behavior.
3.  **Use `nonlocal` to reassign an enclosing variable.**
    -   Reading an enclosing variable does not require `nonlocal`.
    -   Rebinding it inside the nested function does.
4.  **Separate outer-function calls create separate state.**
    -   Each call can create its own closure cells.
5.  **Not every nested function is a closure.**
    -   The inner function must actually refer to a variable from an
        enclosing scope for that variable to be retained as a free
        variable.

## 15. Interview questions and answers

### Q1. What is a closure in Python?

A closure is a function that retains access to variables from its
enclosing scope, even after the enclosing function has finished
executing.

### Q2. Does a closure require returning an inner function?

No. Returning the inner function is a common way to let it outlive the
outer function, but returning it is not a strict requirement for a
function to have a closure.

### Q3. What is a free variable?

A free variable is a variable referenced by a function but defined
outside that function, in an enclosing scope.

### Q4. Why do we use `nonlocal`?

We use `nonlocal` when we want to reassign a variable from the nearest
enclosing function scope.

### Q5. What is late binding in closures?

Late binding means that an enclosing variable is looked up when the
inner function executes, rather than automatically capturing its value
when the function is created.

### Q6. Can multiple closures have independent state?

Yes. Separate calls to the outer function create separate enclosing
variable bindings, so the resulting closures can maintain independent
state.

### Q7. How can you inspect a closure?

Use `function.__closure__` to inspect its closure cells,
`cell.cell_contents` to inspect a cell's value, and
`function.__code__.co_freevars` to inspect free-variable names.

### Q8. What is the difference between a closure and a decorator?

A closure is a function retaining access to enclosing variables. A
decorator is a callable that takes another callable and returns or
replaces it. Decorators are often implemented with closures.

### Q9. Can closures modify enclosing variables?

Yes. Use `nonlocal` when rebinding a variable from an enclosing function
scope.

### Q10. When would you use a closure instead of a class?

Use a closure for a small function that needs to retain a limited amount
of state. Use a class when the behavior and state are more complex or
need a richer interface.

## 16. Interview practice: predict the output

Try answering each question before running the code.

### Practice 1: Basic closure

``` python
def outer():
    x = 10

    def inner():
        print(x)

    return inner

f = outer()
f()
```

**Answer:** `10`

Reason: `inner` retains access to `x` from `outer`.

### Practice 2: Closure with calculation

``` python
def outer():
    x = 5

    def inner():
        return x + 5

    return inner

f = outer()
print(f())
```

**Answer:** `10`

Reason: The closure retains `x = 5`.

### Practice 3: Missing `nonlocal`

``` python
def outer():
    count = 0

    def inner():
        count += 1
        return count

    return inner

f = outer()
print(f())
```

**Answer:** `UnboundLocalError`

Reason: Assignment makes `count` local to `inner`, but it is read before
assignment.

### Practice 4: Updating closure state

``` python
def outer():
    x = 10

    def inner():
        nonlocal x
        x += 5
        return x

    return inner

f = outer()
print(f())
print(f())
```

**Answer:**

``` text
15
20
```

Reason: Both calls share the same closure cell.

### Practice 5: Late binding

``` python
funcs = []

for i in range(3):
    funcs.append(lambda: i)

print([f() for f in funcs])
```

**Answer:** `[2, 2, 2]`

Reason: Each lambda looks up the same `i` when called, after the loop
has completed.

## 17. Quick revision cheat sheet

  Concept           Remember
  ----------------- --------------------------------------------------
  Nested function   Function inside another function
  Enclosing scope   Scope of the outer function
  Closure           Function retaining access to enclosing variables
  Free variable     Variable used but defined outside the function
  `nonlocal`        Rebind an enclosing function variable
  `global`          Rebind a module-level variable
  Late binding      Variable looked up when function executes
  `__closure__`     Closure cells
  `cell_contents`   Value stored in a closure cell
  `co_freevars`     Names of free variables

### 30-second interview explanation

"A closure in Python is a function that remembers and retains access to
variables from its enclosing scope, even after the outer function has
completed execution. It is commonly created by defining an inner
function that uses variables from the outer function and returning that
inner function. Closures are useful for maintaining state, implementing
decorators, data encapsulation, and creating configurable functions. We
can use the `nonlocal` keyword when we need to modify variables from the
enclosing scope."

## 18. Recommended learning sequence

After closures, study these topics in order:

1.  **Decorators:** Build decorators using closures, `*args`,
    `**kwargs`, and `functools.wraps`.
2.  **Generators and iterators:** Understand `yield`, lazy evaluation,
    and the iteration protocol.
3.  **Python memory management:** References, garbage collection,
    reference counting, and object lifetime.
4.  **GIL, threading, and multiprocessing:** Understand Python
    concurrency for backend engineering.

### Final advice

Before moving to decorators, make sure you can independently write and
explain:

-   A counter using a closure and `nonlocal`.
-   A configurable multiplier using a closure.
-   The late-binding example and its default-argument fix.

Understanding these examples means you have the foundation needed to use
closures confidently in real Python code and interviews.
