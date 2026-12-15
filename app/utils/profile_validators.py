# app/utils/profile_validators.py
# Validation for the student profile form.

import math
from datetime import date, datetime

from app.constants import INDIAN_STATES, CATEGORIES, GENDERS, COURSE_LEVELS


def calculate_age(dob):
    """Return age in years for a date of birth."""
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def validate_profile(form):
    """
    Check the profile form.
    Returns (errors, cleaned): a list of error messages and a dictionary of clean values.
    """
    errors = []
    cleaned = {}

    # ----- Date of birth -----
    dob_text = form.get("date_of_birth", "").strip()
    try:
        dob = datetime.strptime(dob_text, "%Y-%m-%d").date()
        age = calculate_age(dob)
        if dob > date.today():
            errors.append("Date of birth cannot be in the future.")
        elif age < 14 or age > 60:
            errors.append("Age must be between 14 and 60 years.")
        else:
            cleaned["date_of_birth"] = dob_text
    except ValueError:
        errors.append("Please enter a valid date of birth.")

    # ----- Gender (optional) -----
    gender = form.get("gender", "").strip()
    if gender and gender not in GENDERS:
        errors.append("Please select a valid gender.")
    else:
        cleaned["gender"] = gender or None

    # ----- State -----
    state = form.get("state", "").strip()
    if state not in INDIAN_STATES:
        errors.append("Please select a valid state.")
    else:
        cleaned["state"] = state

    # ----- Category -----
    category = form.get("category", "").strip()
    if category not in CATEGORIES:
        errors.append("Please select a valid category.")
    else:
        cleaned["category"] = category

    # ----- Annual family income -----
    income_text = form.get("annual_family_income", "").strip().replace(",", "")
    try:
        income = float(income_text)
        if not math.isfinite(income) or income < 0 or income > 100000000:
            errors.append("Annual family income must be between 0 and 10,00,00,000.")
        else:
            cleaned["annual_family_income"] = income
    except ValueError:
        errors.append("Annual family income must be a number.")

    # ----- Marks percentage -----
    marks_text = form.get("marks_percentage", "").strip()
    try:
        marks = float(marks_text)
        if not math.isfinite(marks) or marks < 0 or marks > 100:
            errors.append("Marks percentage must be between 0 and 100.")
        else:
            cleaned["marks_percentage"] = marks
    except ValueError:
        errors.append("Marks percentage must be a number.")

    # ----- Course details -----
    course_name = form.get("course_name", "").strip()
    if len(course_name) < 2 or len(course_name) > 100:
        errors.append("Course name must be between 2 and 100 characters.")
    else:
        cleaned["course_name"] = course_name

    course_level = form.get("course_level", "").strip()
    if course_level not in COURSE_LEVELS:
        errors.append("Please select a valid course level.")
    else:
        cleaned["course_level"] = course_level

    # ----- College details -----
    college_name = form.get("college_name", "").strip()
    if len(college_name) < 2 or len(college_name) > 150:
        errors.append("College name must be between 2 and 150 characters.")
    else:
        cleaned["college_name"] = college_name

    university_name = form.get("university_name", "").strip()
    if len(university_name) > 150:
        errors.append("University name must not be longer than 150 characters.")
    else:
        cleaned["university_name"] = university_name or None

    # ----- Current year (optional) -----
    year_text = form.get("current_year", "").strip()
    if year_text == "":
        cleaned["current_year"] = None
    else:
        try:
            year = int(year_text)
            if year < 1 or year > 6:
                errors.append("Current year must be between 1 and 6.")
            else:
                cleaned["current_year"] = year
        except ValueError:
            errors.append("Current year must be a whole number.")

    return errors, cleaned