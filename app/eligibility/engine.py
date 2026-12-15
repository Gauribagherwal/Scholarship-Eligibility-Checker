# app/eligibility/engine.py
# The rule engine: decides whether a student is eligible for a scholarship.


def inr(value):
    """Format a number in Indian style: 250000 -> ₹2,50,000"""
    number = int(round(value))
    digits = str(abs(number))
    if len(digits) > 3:
        last_three = digits[-3:]
        rest = digits[:-3]
        groups = []
        while len(rest) > 2:
            groups.insert(0, rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.insert(0, rest)
        digits = ",".join(groups + [last_three])
    return "₹" + ("-" if number < 0 else "") + digits


def _check(rule, ok, text):
    """One rule result."""
    return {"rule": rule, "ok": ok, "text": text}


def evaluate(profile, scholarship, categories, states):
    """
    profile      : dict with the student's details
    scholarship  : dict with the scholarship's rules
    categories   : list of allowed categories (empty list = all categories)
    states       : list of allowed states (empty list = all states)

    Returns a dictionary:
        {"eligible": True/False, "checks": [ {rule, ok, text}, ... ]}
    """
    checks = []

    # ---------- Rule 1: minimum marks ----------
    marks = float(profile["marks_percentage"])
    min_marks = scholarship["min_marks_percent"]
    if min_marks is None:
        checks.append(_check("Marks", True, "No minimum marks rule."))
    elif marks >= float(min_marks):
        checks.append(_check(
            "Marks", True,
            f"Your marks {marks:g}% meet the minimum of {float(min_marks):g}%."))
    else:
        checks.append(_check(
            "Marks", False,
            f"Your marks {marks:g}% are below the minimum of {float(min_marks):g}%."))

    # ---------- Rule 2: family income ----------
    income = float(profile["annual_family_income"])
    max_income = scholarship["max_family_income"]
    if max_income is None:
        checks.append(_check("Income", True, "No family income limit."))
    elif income <= float(max_income):
        checks.append(_check(
            "Income", True,
            f"Your income {inr(income)} is within the limit of {inr(max_income)}."))
    else:
        checks.append(_check(
            "Income", False,
            f"Your income {inr(income)} is above the limit of {inr(max_income)}."))

    # ---------- Rule 3: category ----------
    category = profile["category"]
    if not categories:
        checks.append(_check("Category", True, "Open to all categories."))
    elif category in categories:
        checks.append(_check(
            "Category", True,
            f"Your category ({category}) is allowed."))
    else:
        checks.append(_check(
            "Category", False,
            f"Your category ({category}) is not allowed. Only: {', '.join(categories)}."))

    # ---------- Rule 4: state ----------
    state = profile["state"]
    if not states:
        checks.append(_check("State", True, "Open to students of all states."))
    elif state in states:
        checks.append(_check(
            "State", True,
            f"Your state ({state}) is allowed."))
    else:
        checks.append(_check(
            "State", False,
            f"Your state ({state}) is not allowed. Only: {', '.join(states)}."))

    # ---------- Rule 5: course level ----------
    level = profile["course_level"]
    required_level = scholarship["course_level"]
    if not required_level:
        checks.append(_check("Course level", True, "Open to all course levels."))
    elif level == required_level:
        checks.append(_check(
            "Course level", True,
            f"Your course level ({level}) matches."))
    else:
        checks.append(_check(
            "Course level", False,
            f"This is only for {required_level} students. Your level is {level}."))

    eligible = all(item["ok"] for item in checks)
    return {"eligible": eligible, "checks": checks}