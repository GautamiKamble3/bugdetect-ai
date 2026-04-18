def get_suggestion(bug_type):
    suggestions = {
        "Unused Variable": "Remove this variable or use it somewhere in your code.",
        "Missing Return" : "Add a return statement at the end of this function.",
        "Syntax Error"   : "Check your syntax carefully on this line.",
    }
    return suggestions.get(bug_type, "Review this section of your code.")


def calculate_score(bugs):
    score = 100
    for bug in bugs:
        if bug["severity"] == "ERROR":
            score -= 15
        elif bug["severity"] == "WARNING":
            score -= 5
    return max(0, score)  # never go below 0


def get_grade(score):
    if score >= 90:
        return {"label": "Excellent", "color": "grade-green"}
    elif score >= 70:
        return {"label": "Good",      "color": "grade-yellow"}
    elif score >= 50:
        return {"label": "Needs Work","color": "grade-orange"}
    else:
        return {"label": "Poor",      "color": "grade-red"}


def generate_report(bugs):
    if not bugs:
        return {
            "total"      : 0,
            "errors"     : 0,
            "warnings"   : 0,
            "bugs"       : [],
            "score"      : 100,
            "grade"      : {"label": "Excellent", "color": "grade-green"},
        }

    # Add suggestions to each bug
    for bug in bugs:
        bug["suggestion"] = get_suggestion(bug["type"])

    sorted_bugs = sorted(bugs, key=lambda x: x["line"])
    errors      = [b for b in sorted_bugs if b["severity"] == "ERROR"]
    warnings    = [b for b in sorted_bugs if b["severity"] == "WARNING"]
    score       = calculate_score(bugs)
    grade       = get_grade(score)

    return {
        "total"   : len(bugs),
        "errors"  : len(errors),
        "warnings": len(warnings),
        "bugs"    : sorted_bugs,
        "score"   : score,
        "grade"   : grade,
    }