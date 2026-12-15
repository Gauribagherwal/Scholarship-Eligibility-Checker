# app/utils/csrf.py
# Simple CSRF protection for all POST forms.

import secrets
from flask import session, request, abort


def generate_csrf_token():
    """Create a random token once per session and return it."""
    if "_csrf_token" not in session:
        session["_csrf_token"] = secrets.token_hex(16)
    return session["_csrf_token"]


def protect_csrf():
    """Runs before every request. Rejects POST requests with a bad token."""
    if request.method == "POST":
        session_token = session.get("_csrf_token")
        form_token = request.form.get("csrf_token", "")
        if not session_token or not secrets.compare_digest(session_token, form_token):
            abort(400, description="Invalid or missing security token. Please go back and try again.")