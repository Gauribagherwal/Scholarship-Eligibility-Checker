# app/utils/decorators.py

from functools import wraps
from flask import g, redirect, url_for, flash, request


def login_required(view):
    """Allow the page only for logged-in users."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if g.user is None:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)

    return wrapped_view