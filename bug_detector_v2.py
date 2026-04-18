import ast

code = """
def add(a, b):
    result = a + b

def greet(name):
    message = "Hello " + name
    return message

def display():
    print("Welcome!")
"""

tree = ast.parse(code)

print("--- BUG REPORT ---\n")

# Loop through all function definitions
for node in ast.walk(tree):
    if isinstance(node, ast.FunctionDef):
        
        func_name = node.name
        func_line = node.lineno  # ← line number of function!
        
        # Check if function has a return statement
        has_return = any(
            isinstance(child, ast.Return) and child.value is not None
            for child in ast.walk(node)
        )
        
        # Check if function has any assignments inside
        has_assignment = any(
            isinstance(child, ast.Assign)
            for child in ast.walk(node)
        )
        
        # Bug condition: has assignment but no return
        if has_assignment and not has_return:
            print(f"⚠️  Line {func_line}: Function '{func_name}' "
                  f"has assignments but no return statement!")
        else:
            print(f"✅  Line {func_line}: Function '{func_name}' looks fine!")