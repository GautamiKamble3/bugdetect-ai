import ast

# =====================
# Step 1: Code to analyze
# =====================
#code = """
#x = 10
#y = 20
#print(y)
#"""
#code = """
#x = 10
#y = 20
#print(x)
#print(y)
#"""

code = """
a = 1
b = 2
c = 3
print(a)
"""

# =====================
# Step 2: Parse into AST tree
# =====================
tree = ast.parse(code)

# =====================
# Step 3: Collect assigned variables
# =====================
assigned = set()  # variables that were assigned

for node in ast.walk(tree):
    if isinstance(node, ast.Assign):
        for target in node.targets:
            if isinstance(target, ast.Name):
                assigned.add(target.id)

print("Assigned variables:", assigned)

# =====================
# Step 4: Collect used variables
# =====================
used = set()  # variables that were used/called

for node in ast.walk(tree):
    if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
        used.add(node.id)

print("Used variables:", used)

# =====================
# Step 5: Find unused = assigned but never used
# =====================
unused = assigned - used

print("\n--- BUG REPORT ---")
if unused:
    for var in unused:
        print(f"⚠️  Unused variable detected: '{var}'")
else:
    print("✅ No unused variables found!")