import ast

def detect_missing_return(tree):
    bugs = []

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):

            has_return = any(
                isinstance(child, ast.Return) and child.value is not None
                for child in ast.walk(node)
            )

            has_assignment = any(
                isinstance(child, ast.Assign)
                for child in ast.walk(node)
            )

            if has_assignment and not has_return:
                bugs.append({
                    "severity": "ERROR",
                    "type": "Missing Return",
                    "message": f"Function '{node.name}' has assignments but no return statement.",
                    "line": node.lineno
                })

    return bugs