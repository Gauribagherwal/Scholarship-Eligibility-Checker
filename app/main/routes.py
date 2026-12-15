# app/main/routes.py
# Routes (web addresses) for the home page.

from flask import render_template

from app.main import main_bp
from app.db import query_one


@main_bp.route("/")
def index():
    # Show live numbers from the database on the home page
    total_scholarships = query_one(
        "SELECT COUNT(*) AS total FROM scholarships WHERE is_active = 1"
    )["total"]
    total_students = query_one(
        "SELECT COUNT(*) AS total FROM users WHERE is_admin = 0"
    )["total"]

    return render_template(
        "index.html",
        total_scholarships=total_scholarships,
        total_students=total_students,
    )