# app/student/routes.py
# View and edit the student profile.

import sqlite3
from datetime import date, datetime

from flask import render_template, request, redirect, url_for, flash, g

from app.student import student_bp
from app.db import query_one, execute_db
from app.utils.decorators import login_required
from app.utils.profile_validators import validate_profile, calculate_age
from app.constants import INDIAN_STATES, CATEGORIES, GENDERS, COURSE_LEVELS


def get_profile(user_id):
    return query_one("SELECT * FROM student_profiles WHERE user_id = ?", (user_id,))


# ---------------------------------------------------------------
# VIEW PROFILE
# ---------------------------------------------------------------
@student_bp.route("/profile")
@login_required
def profile():
    profile_row = get_profile(g.user["id"])
    if profile_row is None:
        flash("Please complete your profile first.", "info")
        return redirect(url_for("student.edit_profile"))

    dob = datetime.strptime(profile_row["date_of_birth"], "%Y-%m-%d").date()
    return render_template(
        "student/profile.html",
        profile=profile_row,
        age=calculate_age(dob),
        dob_display=dob.strftime("%d %B %Y"),
    )


# ---------------------------------------------------------------
# CREATE OR EDIT PROFILE
# ---------------------------------------------------------------
@student_bp.route("/profile/edit", methods=["GET", "POST"])
@login_required
def edit_profile():
    existing = get_profile(g.user["id"])

    # Values used to fill the form
    form = dict(existing) if existing else {}

    if request.method == "POST":
        form = request.form.to_dict()
        errors, cleaned = validate_profile(request.form)

        if errors:
            for message in errors:
                flash(message, "danger")
        else:
            try:
                if existing:
                    execute_db(
                        """UPDATE student_profiles SET
                               date_of_birth = ?, gender = ?, state = ?, category = ?,
                               annual_family_income = ?, marks_percentage = ?,
                               course_name = ?, course_level = ?, college_name = ?,
                               university_name = ?, current_year = ?,
                               updated_at = datetime('now')
                           WHERE user_id = ?""",
                        (
                            cleaned["date_of_birth"], cleaned["gender"], cleaned["state"],
                            cleaned["category"], cleaned["annual_family_income"],
                            cleaned["marks_percentage"], cleaned["course_name"],
                            cleaned["course_level"], cleaned["college_name"],
                            cleaned["university_name"], cleaned["current_year"],
                            g.user["id"],
                        ),
                    )
                    flash("Profile updated successfully.", "success")
                else:
                    execute_db(
                        """INSERT INTO student_profiles
                               (user_id, date_of_birth, gender, state, category,
                                annual_family_income, marks_percentage, course_name,
                                course_level, college_name, university_name, current_year)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                        (
                            g.user["id"], cleaned["date_of_birth"], cleaned["gender"],
                            cleaned["state"], cleaned["category"],
                            cleaned["annual_family_income"], cleaned["marks_percentage"],
                            cleaned["course_name"], cleaned["course_level"],
                            cleaned["college_name"], cleaned["university_name"],
                            cleaned["current_year"],
                        ),
                    )
                    flash("Profile saved successfully.", "success")
                return redirect(url_for("student.profile"))
            except sqlite3.Error:
                flash("Could not save your profile. Please try again.", "danger")

    return render_template(
        "student/edit_profile.html",
        form=form,
        is_new=existing is None,
        states=INDIAN_STATES,
        categories=CATEGORIES,
        genders=GENDERS,
        course_levels=COURSE_LEVELS,
        today=date.today().isoformat(),
    )