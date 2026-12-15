# app/eligibility/routes.py
# Shows eligible and non-eligible scholarships for the logged-in student.
from datetime import date

from flask import render_template, request, redirect, url_for, flash, g, send_file

from app.eligibility import eligibility_bp
from app.eligibility.engine import evaluate, inr
from app.db import query_all, query_one
from app.scholarships.routes import deadline_info
from app.utils.decorators import login_required
from app.utils.pdf_report import build_eligibility_report

def build_rule_map(table, column):
    """Return {scholarship_id: [values]} for the categories or states table."""
    result = {}
    # table and column are fixed texts written by us
    for row in query_all(f"SELECT scholarship_id, {column} FROM {table} ORDER BY {column}"):
        result.setdefault(row["scholarship_id"], []).append(row[column])
    return result


def get_eligibility_results(user_id):
    """
    Check every active scholarship for one student.
    Returns (profile, list_of_results) or (None, []) if there is no profile.
    """
    profile = query_one(
        "SELECT * FROM student_profiles WHERE user_id = ?", (user_id,)
    )
    if profile is None:
        return None, []

    profile = dict(profile)
    scholarships = query_all(
        "SELECT * FROM scholarships WHERE is_active = 1 ORDER BY name"
    )
    category_map = build_rule_map("scholarship_categories", "category")
    state_map = build_rule_map("scholarship_states", "state")

    results = []
    for row in scholarships:
        item = dict(row)
        item["result"] = evaluate(
            profile, item,
            category_map.get(row["id"], []),
            state_map.get(row["id"], []),
        )
        item["dl"] = deadline_info(row["deadline"])
        results.append(item)

    return profile, results


@eligibility_bp.route("/")
@login_required
def check():
    profile, results = get_eligibility_results(g.user["id"])

    if profile is None:
        flash("Please complete your profile before checking eligibility.", "info")
        return redirect(url_for("student.edit_profile"))

    show = request.args.get("show", "all")
    if show not in ("all", "eligible", "not_eligible"):
        show = "all"

    # Counts before filtering
    eligible_list = [r for r in results if r["result"]["eligible"]]
    eligible_count = len(eligible_list)
    not_eligible_count = len(results) - eligible_count

    # Money from eligible scholarships whose deadlines are still open
    potential = sum(
        r["amount"] for r in eligible_list
        if r["amount"] and not r["dl"]["expired"]
    )

    # Filter tabs
    if show == "eligible":
        shown = eligible_list
    elif show == "not_eligible":
        shown = [r for r in results if not r["result"]["eligible"]]
    else:
        shown = results

    # Eligible first, then fewer failed rules first, then by name
    shown = sorted(
        shown,
        key=lambda r: (
            not r["result"]["eligible"],
            sum(1 for c in r["result"]["checks"] if not c["ok"]),
            r["name"].lower(),
        ),
    )

    saved_ids = {
        row["scholarship_id"] for row in query_all(
            "SELECT scholarship_id FROM saved_scholarships WHERE user_id = ?",
            (g.user["id"],),
        )
    }

    return render_template(
        "eligibility/results.html",
        profile=profile,
        results=shown,
        total=len(results),
        eligible_count=eligible_count,
        not_eligible_count=not_eligible_count,
        potential_amount=inr(potential),
        show=show,
        saved_ids=saved_ids,
        inr=inr,
    )


# ---------------------------------------------------------------
# DOWNLOAD THE PDF REPORT
# ---------------------------------------------------------------
@eligibility_bp.route("/report.pdf")
@login_required
def download_report():
    profile, results = get_eligibility_results(g.user["id"])
    if profile is None:
        flash("Please complete your profile before downloading the report.", "info")
        return redirect(url_for("student.edit_profile"))

    pdf_file = build_eligibility_report(g.user, profile, results)
    filename = f"eligibility_report_{date.today().isoformat()}.pdf"
    return send_file(
        pdf_file,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename,
    )