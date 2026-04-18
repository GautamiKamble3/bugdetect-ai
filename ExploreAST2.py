import ast

code = """
def add(a, b):
    result = a + b

def greet(name):
    print("Hello", name)
    return name
"""

tree = ast.parse(code)

# Walk through every node
for node in ast.walk(tree):
    print(type(node).__name__)