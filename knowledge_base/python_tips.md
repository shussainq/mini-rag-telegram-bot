# Python Tips and Tricks

## List Comprehensions
List comprehensions provide a concise way to create lists from iterables.
Example: squares = [x**2 for x in range(10)]
With condition: evens = [x for x in range(20) if x % 2 == 0]

## f-Strings (Formatted String Literals)
Use f-strings for clean, readable string formatting in Python 3.6+.
Example: name = 'Alice'; age = 30; print(f'Hello, {name}! You are {age} years old.')
You can even put expressions inside: print(f'2 + 2 = {2 + 2}')

## Context Managers (with statement)
Use 'with' statements to automatically handle resource cleanup.
Example: with open('file.txt', 'r') as f: content = f.read()
This ensures the file is closed even if an error occurs.

## Virtual Environments
Always use virtual environments to isolate project dependencies.
Create one: python -m venv venv
Activate (Windows): venv\Scripts\activate
Activate (Mac/Linux): source venv/bin/activate
Install packages inside: pip install <package>

## Unpacking
Python supports tuple/list unpacking for clean variable assignment.
Example: a, b, c = [1, 2, 3]
Swap variables: a, b = b, a
Extended: first, *rest = [1, 2, 3, 4]  → first=1, rest=[2,3,4]

## Dictionary Comprehensions
Similar to list comprehensions but for dictionaries.
Example: squared = {x: x**2 for x in range(5)}
→ {0: 0, 1: 1, 2: 4, 3: 9, 4: 16}

## Enumerate and Zip
Use enumerate() to get index + value in loops:
  for i, val in enumerate(['a', 'b', 'c']): print(i, val)
Use zip() to iterate over two lists simultaneously:
  for name, score in zip(names, scores): print(name, score)
