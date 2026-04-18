import ast

code = """
x = 5 + 3
print(x)
"""

tree = ast.parse(code)
print(ast.dump(tree, indent=4))