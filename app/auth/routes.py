# app/auth/routes.py
# Registration, login and logout.

import sqlite3
from urllib.parse import urlparse

from flask import (
    render_template, request, redirect, url_for, flash, session, g
)
from werkzeug.security import generate_password_hash, check_password_hash

from app.auth import auth_bp
from app.db import query_one, execute_db
from app.utils.validators import validate_registration, validate_login


# Runs before EVERY request: find out who is logged in
@auth_bp.before_app_request
def load_logged_in_user():
    user_id = session.get("user_id")
    if user_id is None:
        g.user = None
    else:
        g.user = query_one(
            "SELECT id, full_name, email, is_admin FROM users WHERE id = ?",
            (user_id,),
        )
        if g.user is None:
            session.clear()


def is_safe_redirect(target):
    """Allow only redirects inside our own website."""
    if not target:
        return False
    parsed = urlparse(target)
    return parsed.scheme == "" and parsed.netloc == "" and target.startswith("/")


# REGISTER
@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if g.user:
        return redirect(url_for("dashboard.index"))

    form = {"full_name": "", "email": ""}

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        form = {"full_name": full_name, "email": email}

        errors = validate_registration(
            full_name, email, password, confirm_password
        )

        if not errors and query_one(
            "SELECT id FROM users WHERE email = ?", (email,)
        ):
            errors.append("An account with this email already exists.")

        if errors:
            for message in errors:
                flash(message, "danger")
        else:
            try:
                execute_db(
                    "INSERT INTO users (full_name, email, password_hash) VALUES (?, ?, ?)",
                    (full_name, email, generate_password_hash(password)),
                )
            except sqlite3.IntegrityError:
                flash("An account with this email already exists.", "danger")
            except sqlite3.Error:
                flash("Something went wrong while saving. Please try again.", "danger")
            else:
                flash("Registration successful! Please log in.", "success")
                return redirect(url_for("auth.login"))

    return render_template("auth/register.html", form=form)


# LOGIN
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if g.user:
        return redirect(url_for("dashboard.index"))

    email = ""

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        errors = validate_login(email, password)

        if errors:
            for message in errors:
                flash(message, "danger")
        else:
            user = query_one(
                "SELECT id, password_hash FROM users WHERE email = ?", (email,)
            )

            if user is None or not check_password_hash(user["password_hash"], password):
                flash("Invalid email or password.", "danger")
            else:
                session.clear()
                session["user_id"] = user["id"]
                flash("Welcome back! You are logged in.", "success")

                next_page = request.args.get("next")
                if is_safe_redirect(next_page):
                    return redirect(next_page)
                return redirect(url_for("dashboard.index"))

    return render_template("auth/login.html", email=email)


# LOGOUT (POST only, protected by the CSRF token)
@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.index"))