# app/utils/validators.py
# Input validation functions.

import re

EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z .'-]*$")


def validate_registration(full_name, email, password, confirm_password):
    """Check the registration form. Returns a list of error messages."""
    errors = []

    # Name
    if len(full_name) < 2 or len(full_name) > 100:
        errors.append("Full name must be between 2 and 100 characters.")
    elif not NAME_PATTERN.match(full_name):
        errors.append("Full name can contain only letters, spaces, dots, hyphens and apostrophes.")

    # Email
    if len(email) > 120 or not EMAIL_PATTERN.match(email):
        errors.append("Please enter a valid email address.")

    # Password
    if len(password) < 8:
        errors.append("Password must be at least 8 characters long.")
    if len(password) > 72:
        errors.append("Password must not be longer than 72 characters.")
    if not re.search(r"[A-Za-z]", password) or not re.search(r"[0-9]", password):
        errors.append("Password must contain at least one letter and one number.")

    # Confirm password
    if password != confirm_password:
        errors.append("Password and confirm password do not match.")

    return errors


def validate_login(email, password):
    """Check the login form. Returns a list of error messages."""
    errors = []
    if not email:
        errors.append("Email is required.")
    if not password:
        errors.append("Password is required.")
    return errors