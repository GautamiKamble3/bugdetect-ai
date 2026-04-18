import ast

def detect_syntax_errors(code):
    bugs = []

    try:
        ast.parse(code)

    except SyntaxError as e:
        # Clean up the message
        message = str(e.msg) if e.msg else "Invalid syntax"

        bugs.append({
            "severity"  : "ERROR",
            "type"      : "Syntax Error",
            "message"   : f"{message} — check this line carefully.",
            "line"      : e.lineno if e.lineno else 0,
            "suggestion": "Fix the syntax error first before running other checks."
        })

    return bugs