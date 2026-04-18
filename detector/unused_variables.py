import ast

def detect_unused_variables(tree):
    bugs = []
    assigned = {}
    used = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    assigned[target.id] = target.lineno

    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            used.add(node.id)

    unused = set(assigned.keys()) - used

    for var in unused:
        bugs.append({
            "severity": "WARNING",
            "type": "Unused Variable",
            "message": f"Variable '{var}' is assigned but never used.",
            "line": assigned[var]
        })

    return bugs