# Python Memory, Object Model, Garbage Collection & GIL

Interview-focused notes covering references, mutability, shallow/deep copy, garbage collection, and GIL trade-offs.

## 1. References in Python

A Python variable is a **name that refers to an object**. It is not a box that directly contains the object.

```python
a = 10
b = a

print(id(a))
print(id(b))
print(a is b)
```

`a` and `b` refer to the same integer object in this example.

### `id()`, `is`, and `==`

- `id(obj)` returns an object's identity during its lifetime.
- `is` checks whether two references point to the exact same object.
- `==` checks whether two objects have equal values.

```python
a = [1, 2, 3]
b = [1, 2, 3]

print(a == b)  # True: equal contents
print(a is b)  # False: different list objects
```

### Multiple references to one mutable object

```python
a = [10, 20, 30]
b = a

b.append(40)

print(a)  # [10, 20, 30, 40]
print(b)  # [10, 20, 30, 40]
```

Both names refer to the same list. Mutating the list through either reference is visible through the other.

### Passing objects to functions

Python uses **call by sharing** (also described as passing object references by assignment).

```python
def update_list(items):
    items.append(100)

numbers = [10, 20, 30]
update_list(numbers)

print(numbers)  # [10, 20, 30, 100]
```

The parameter `items` refers to the same list object as `numbers`.

Reassignment is different from mutation:

```python
def update_list(items):
    items = [100, 200]  # Rebinds the local name only

numbers = [10, 20, 30]
update_list(numbers)

print(numbers)  # [10, 20, 30]
```

**Remember:**
- Mutating an object through a reference can affect every reference to that object.
- Reassigning a local parameter does not reassign the caller's variable.

---

## 2. Mutability and Immutability

Mutability describes whether an object's state can be changed after it is created.

### Mutable objects

Common mutable built-in types:

- `list`
- `dict`
- `set`
- Most user-defined class instances

```python
numbers = [10, 20, 30]
before = id(numbers)

numbers.append(40)

after = id(numbers)

print(numbers)           # [10, 20, 30, 40]
print(before == after)   # True
```

The list's identity stays the same while its contents change.

### Immutable objects

Common immutable built-in types:

- `int`
- `float`
- `bool`
- `str`
- `tuple` (with an important qualification)
- `frozenset`
- `bytes`

```python
name = "Python"
before = id(name)

name = name + " Developer"
after = id(name)

print(name)             # Python Developer
print(before == after)  # Typically False
```

String concatenation creates a new string object and rebinds `name`. The original string was not modified.

### Important tuple qualification

A tuple cannot have its element references replaced, but it can contain mutable objects.

```python
data = ([10, 20], 30)

data[0].append(40)
print(data)  # ([10, 20, 40], 30)

# This raises TypeError:
# data[0] = [100, 200]
```

The tuple is unchanged; the list inside it was mutated.

### Mutable default argument pitfall

Default argument objects are created once when the function is defined, not on every call.

```python
def add_item(item, items=[]):
    items.append(item)
    return items

print(add_item(10))  # [10]
print(add_item(20))  # [10, 20]
print(add_item(30))  # [10, 20, 30]
```

Safer pattern:

```python
def add_item(item, items=None):
    if items is None:
        items = []

    items.append(item)
    return items

print(add_item(10))  # [10]
print(add_item(20))  # [20]
print(add_item(30))  # [30]
```

Use `None` as the default when you need a fresh mutable object per call.

---

## 3. Assignment, Shallow Copy, and Deep Copy

Consider a nested list:

```python
original = [[1, 2], [3, 4]]
```

There are three different operations to understand.

### A. Direct assignment: no copy

```python
original = [[1, 2], [3, 4]]
copied = original

print(original is copied)  # True

copied[0].append(100)
print(original)  # [[1, 2, 100], [3, 4]]
```

Both names refer to the same outer list.

### B. Shallow copy

A shallow copy creates a new outer container but keeps references to the original nested objects.

Ways to make a shallow list copy:

```python
import copy

original = [[1, 2], [3, 4]]

copied_a = copy.copy(original)
copied_b = original.copy()
copied_c = original[:]
```

Example:

```python
original = [[1, 2], [3, 4]]
copied = copy.copy(original)

print(original is copied)        # False
print(original[0] is copied[0])  # True
```

The outer lists are different, but their inner lists are shared.

Changing the outer list:

```python
copied.append([5, 6])

print(original)  # [[1, 2], [3, 4]]
print(copied)    # [[1, 2], [3, 4], [5, 6]]
```

Changing a shared inner list:

```python
copied[0].append(100)

print(original)  # [[1, 2, 100], [3, 4]]
```

### C. Deep copy

A deep copy recursively copies nested objects, producing an independent object structure in typical container cases.

```python
import copy

original = [[1, 2], [3, 4]]
copied = copy.deepcopy(original)

print(original is copied)        # False
print(original[0] is copied[0])  # False

copied[0].append(100)

print(original)  # [[1, 2], [3, 4]]
print(copied)    # [[1, 2, 100], [3, 4]]
```

### Comparison

| Operation | New outer object? | Nested objects shared? |
|---|---:|---:|
| `copied = original` | No | Yes |
| `copy.copy(original)` | Yes | Yes |
| `copy.deepcopy(original)` | Yes | Usually no, recursively copied |

### Backend configuration example

```python
import copy

default_config = {
    "database": {
        "host": "localhost",
        "port": 5432
    },
    "debug": False
}

production_config = copy.deepcopy(default_config)
production_config["database"]["host"] = "prod-db.example.com"

print(default_config["database"]["host"])  # localhost
```

A shallow copy would share the nested `database` dictionary, so changing its `host` through the copy would also affect the original.

### When to use each

- Direct assignment: when shared access is intentional.
- Shallow copy: when you need a separate outer container and sharing nested objects is safe.
- Deep copy: when you need an independent nested structure.

Deep copying can be expensive. Some objects, such as files, sockets, database connections, and custom class instances, may need special handling or may not be meaningfully deep-copyable.

---

## 4. Garbage Collection in Python

Objects occupy memory. Python needs to reclaim objects that are no longer reachable or needed.

In standard CPython, memory management primarily involves:

1. Reference counting.
2. Cyclic garbage collection.

### A. Reference counting

CPython tracks references to objects. When an object's reference count reaches zero, it can generally be reclaimed immediately.

```python
import sys

a = [10, 20, 30]
print(sys.getrefcount(a))
```

`sys.getrefcount()` temporarily creates an additional reference for the call, so its displayed value is typically one higher than the count you might expect.

More references:

```python
b = a
c = a

print(sys.getrefcount(a))
```

Remove references:

```python
del b
del c
```

`del` removes a name or reference. It does not necessarily destroy the object if other references still exist.

### B. Circular references

Reference counting alone cannot reclaim a cycle when objects keep references to one another.

```python
class Demo:
    pass

a = Demo()
b = Demo()

a.other = b
b.other = a

del a
del b
```

The two objects refer to each other. Their reference counts may remain non-zero even though the cycle is no longer reachable from the program.

CPython's cyclic garbage collector can detect and reclaim such unreachable cycles.

### C. The `gc` module

```python
import gc

print(gc.isenabled())  # Is automatic cyclic GC enabled?
print(gc.get_count())  # Generation allocation counters
print(gc.collect())    # Request a collection
```

- `gc.isenabled()` reports whether automatic cyclic GC is enabled.
- `gc.get_count()` returns allocation counters for the generations.
- `gc.collect()` requests a collection and returns the number of collected objects.

### D. Generational collection

CPython's cyclic collector uses generations to organize objects by age. Younger objects are checked more frequently; objects that survive collections can move into older generations.

Conceptually:

- Generation 0: young objects.
- Generation 1: objects that survived earlier collections.
- Generation 2: older, long-lived objects.

**Version note:** CPython's garbage-collector implementation and generation details have evolved across Python releases. Treat the above as the traditional generational model rather than assuming identical internals in every release.

### E. Does Python always return freed memory to the OS?

No. An object can be destroyed while the memory previously used by it remains reserved by Python's allocator for reuse.

Therefore, process memory usage may not fall immediately after deleting objects.

Not every memory issue is a garbage-collection issue. A global cache, for example, can keep references to objects and prevent them from being reclaimed.

---

## 5. GIL: Global Interpreter Lock

### A. What is the GIL?

The **Global Interpreter Lock (GIL)** is a mechanism in traditional GIL-enabled CPython builds that allows only one thread at a time to execute Python bytecode within an interpreter.

Even on a multi-core machine, multiple threads in one traditional CPython interpreter generally cannot execute Python bytecode in parallel.

Historically, the GIL simplified interpreter implementation and memory management, including reference counting.

### B. Does the GIL mean Python cannot use threads?

No. Threads are still useful, especially for I/O-bound work.

### C. CPU-bound vs I/O-bound tasks

**CPU-bound tasks** spend most of their time doing computation.

Examples:
- Large mathematical calculations.
- CPU-heavy image processing.
- Complex algorithms.
- Intensive data transformations.

**I/O-bound tasks** spend much of their time waiting for external operations.

Examples:
- HTTP/API requests.
- Database queries.
- Reading files.
- Network communication.

### D. Why threading helps I/O-bound work

When a thread waits for blocking I/O, the GIL is commonly released, allowing another thread to run Python code.

```python
import threading

def call_api_1():
    pass  # Replace with an actual blocking API request

def call_api_2():
    pass

t1 = threading.Thread(target=call_api_1)
t2 = threading.Thread(target=call_api_2)

t1.start()
t2.start()

t1.join()
t2.join()
```

The threads can overlap their waiting time. This can improve throughput for I/O-heavy workloads.

### E. Why threading may not help CPU-bound work

```python
def calculate():
    total = 0
    for i in range(10_000_000):
        total += i
    return total
```

In traditional GIL-enabled CPython, multiple threads running CPU-heavy Python code generally cannot execute that bytecode in parallel across CPU cores. Thread switching adds overhead, so extra threads may not improve performance.

### F. Alternatives and trade-offs

| Approach | Good fit | Trade-off |
|---|---|---|
| Threading | I/O-bound work | Shared state needs synchronization |
| Multiprocessing | CPU-bound work | More memory and inter-process communication overhead |
| `asyncio` | Many concurrent I/O operations | Requires async-compatible code and cooperative scheduling |
| Native extensions | CPU-heavy operations | Depends on extension implementation; some release the GIL |

### G. Multiprocessing example

```python
from multiprocessing import Process

def calculate():
    total = sum(range(10_000_000))
    print(total)

if __name__ == "__main__":
    p1 = Process(target=calculate)
    p2 = Process(target=calculate)

    p1.start()
    p2.start()

    p1.join()
    p2.join()
```

Each process has its own interpreter and, in traditional CPython, its own GIL. Separate processes can run on separate CPU cores.

The `if __name__ == "__main__":` guard is important for portable multiprocessing, particularly on platforms that use the spawn start method.

### H. Free-threaded CPython

CPython introduced optional free-threaded builds beginning with Python 3.13. These builds can run without the traditional GIL.

Important points:

- Not every Python installation is a free-threaded build.
- Extensions and dependencies need compatible support.
- Thread safety and synchronization still matter.
- Performance depends on the workload.

Do not assume every Python application runs without a GIL.

---

## 6. Quick Interview Revision

| Topic | Key point |
|---|---|
| Reference | A name refers to an object |
| `is` | Checks object identity |
| `==` | Checks value equality |
| Mutable | Object can be modified |
| Immutable | Object cannot be modified |
| Shallow copy | New outer object; nested references shared |
| Deep copy | Recursively copies nested objects |
| Reference counting | Tracks references to an object |
| Cyclic GC | Helps reclaim unreachable reference cycles |
| GIL | Traditional CPython lock limiting simultaneous Python bytecode execution by threads |
| Threading | Generally useful for I/O-bound workloads |
| Multiprocessing | Useful for CPU-bound workloads |
| `asyncio` | Cooperative concurrency, commonly used for I/O-bound workloads |

## 7. Interview Questions to Practise

1. What is the difference between `is` and `==`?
2. Does Python pass arguments by value or by reference? Explain call by sharing.
3. What happens when two variables refer to the same list?
4. What is the difference between mutable and immutable objects?
5. Why is a tuple containing a list not deeply immutable?
6. Why are mutable default arguments dangerous?
7. What is the difference between assignment, shallow copy, and deep copy?
8. When would you use `copy.deepcopy()` in a backend application?
9. How does reference counting work in CPython?
10. Why is cyclic garbage collection needed?
11. Does `del` immediately free an object?
12. Why might process memory stay high after objects are deleted?
13. What is the GIL?
14. Why can threading help I/O-bound tasks but not usually speed up CPU-bound Python bytecode in traditional CPython?
15. Compare threading, multiprocessing, and asyncio.
16. What are free-threaded CPython builds?

## 8. Practice Exercises

### Exercise 1: Shared reference

Predict the output:

```python
a = [1, 2, 3]
b = a
b.append(4)

print(a)
print(a is b)
```

### Exercise 2: Reassignment vs mutation

Predict the output:

```python
def update(items):
    items = [100, 200]

numbers = [1, 2, 3]
update(numbers)

print(numbers)
```

### Exercise 3: Shallow copy

Predict the output:

```python
import copy

a = [[1, 2], [3, 4]]
b = copy.copy(a)

b[0].append(5)
b.append([6, 7])

print(a)
print(b)
```

### Exercise 4: Deep copy

Rewrite Exercise 3 using `copy.deepcopy()`. Predict how the output changes.

### Exercise 5: Mutable default argument

Fix this function so that each call without an explicit list starts with a fresh list:

```python
def add_value(value, values=[]):
    values.append(value)
    return values
```

### Exercise 6: Concurrency choice

Choose threading, multiprocessing, or asyncio and explain why:

1. A service makes hundreds of independent HTTP requests.
2. A program performs CPU-heavy calculations.
3. An application handles many concurrent network connections using async-compatible libraries.

---

## 9. Key Takeaways

- Variables are names bound to objects.
- Multiple names can refer to the same object.
- Mutation changes an object; reassignment changes what a name refers to.
- Mutable default arguments can retain state between function calls.
- Shallow copies share nested objects; deep copies recursively duplicate them.
- CPython uses reference counting and cyclic garbage collection.
- The traditional GIL limits parallel execution of Python bytecode by threads within one interpreter.
- Threading is commonly useful for I/O-bound work; multiprocessing is commonly useful for CPU-bound work.
- Free-threaded CPython is available as an optional build, but compatibility and performance need consideration.

**Suggested learning sequence:** First practise references and mutability, then shallow/deep copy, then garbage collection, and finally threading, multiprocessing, asyncio, race conditions, and thread safety.
