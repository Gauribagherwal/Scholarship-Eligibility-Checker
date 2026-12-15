# app/dashboard/routes.py
# Dashboard, application status tracking.

from flask import render_template, request, redirect, url_for, flash, g, abort

from app.dashboard import dashboard_bp
from app.db import query_all, query_one, execute_db
from app.utils.decorators import login_required
from app.auth.routes import is_safe_redirect
from app.constants import APPLICATION_STATUSES
from app.eligibility.routes import get_eligibility_results
from app.scholarships.routes import deadline_info


# ---------------------------------------------------------------
# DASHBOARD
# ---------------------------------------------------------------
@dashboard_bp.route("/")
@login_required
def index():
    user_id = g.user["id"]

    # 1. Scholarships that are active and not expired
    total_available = query_one(
        "SELECT COUNT(*) AS n FROM scholarships "
        "WHERE is_active = 1 AND (deadline IS NULL OR deadline >= date('now'))"
    )["n"]

    # 2. Eligibility (uses the engine from Step 7)
    profile, results = get_eligibility_results(user_id)
    has_profile = profile is not None
    eligible_open = [
        r for r in results if r["result"]["eligible"] and not r["dl"]["expired"]
    ]

    # 3. Eligible scholarships whose deadline is within 30 days (nearest first)
    upcoming = sorted(
        [r for r in eligible_open
         if r["dl"]["days_left"] is not None and r["dl"]["days_left"] <= 30],
        key=lambda r: r["dl"]["days_left"],
    )[:5]

    # 4. Saved scholarships (with the application status, if any)
    saved_rows = query_all(
        """SELECT s.id, s.name, s.provider, s.amount, s.amount_note, s.deadline,
                  a.status AS app_status
           FROM saved_scholarships sv
           JOIN scholarships s ON s.id = sv.scholarship_id
           LEFT JOIN applications a
                  ON a.scholarship_id = s.id AND a.user_id = sv.user_id
           WHERE sv.user_id = ?
           ORDER BY sv.saved_at DESC""",
        (user_id,),
    )
    saved = []
    for row in saved_rows:
        item = dict(row)
        item["dl"] = deadline_info(row["deadline"])
        saved.append(item)

    # 5. Applications being tracked
    app_rows = query_all(
        """SELECT a.status, a.updated_at, s.id, s.name, s.deadline
           FROM applications a
           JOIN scholarships s ON s.id = a.scholarship_id
           WHERE a.user_id = ?
           ORDER BY a.updated_at DESC""",
        (user_id,),
    )
    applications = []
    status_counts = {status: 0 for status in APPLICATION_STATUSES}
    for row in app_rows:
        item = dict(row)
        item["dl"] = deadline_info(row["deadline"])
        applications.append(item)
        status_counts[row["status"]] += 1

    return render_template(
        "dashboard.html",
        has_profile=has_profile,
        total_available=total_available,
        eligible_count=len(eligible_open),
        saved=saved,
        saved_count=len(saved),
        applications=applications,
        status_counts=status_counts,
        upcoming=upcoming,
        statuses=APPLICATION_STATUSES,
    )


# ---------------------------------------------------------------
# SET OR CHANGE APPLICATION STATUS (POST only)
# ---------------------------------------------------------------
@dashboard_bp.route("/application/<int:scholarship_id>", methods=["POST"])
@login_required
def set_status(scholarship_id):
    status = request.form.get("status", "")
    next_page = request.form.get("next")

    scholarship = query_one(
        "SELECT id, name FROM scholarships WHERE id = ? AND is_active = 1",
        (scholarship_id,),
    )
    if scholarship is None:
        abort(404)

    if status not in APPLICATION_STATUSES:
        flash("Please choose a valid application status.", "danger")
    else:
        # Insert a new row, or update the status if the row already exists
        execute_db(
            """INSERT INTO applications (user_id, scholarship_id, status)
               VALUES (?, ?, ?)
               ON CONFLICT (user_id, scholarship_id)
               DO UPDATE SET status = excluded.status, updated_at = datetime('now')""",
            (g.user["id"], scholarship_id, status),
        )
        flash(f"Status of '{scholarship['name']}' set to {status}.", "success")

    if is_safe_redirect(next_page):
        return redirect(next_page)
    return redirect(url_for("dashboard.index"))


# ---------------------------------------------------------------
# STOP TRACKING AN APPLICATION (POST only)
# ---------------------------------------------------------------
@dashboard_bp.route("/application/<int:scholarship_id>/remove", methods=["POST"])
@login_required
def remove_application(scholarship_id):
    execute_db(
        "DELETE FROM applications WHERE user_id = ? AND scholarship_id = ?",
        (g.user["id"], scholarship_id),
    )
    flash("Application removed from tracking.", "info")
    return redirect(url_for("dashboard.index"))

# ---------------------------------------------------------------
# DOCUMENT CHECKLIST
# ---------------------------------------------------------------
@dashboard_bp.route("/documents")
@login_required
def checklist():
    user_id = g.user["id"]

    # 1. Saved scholarships
    saved_ids = {
        r["scholarship_id"] for r in query_all(
            "SELECT scholarship_id FROM saved_scholarships WHERE user_id = ?",
            (user_id,)
        )
    }

    # 2. Eligible and open scholarships
    profile, results = get_eligibility_results(user_id)

    eligible_ids = {
        r["id"] for r in results
        if r["result"]["eligible"] and not r["dl"]["expired"]
    }

    relevant_ids = saved_ids | eligible_ids

    # 3. Student document readiness
    ready_map = {
        r["document_name"]: bool(r["is_ready"])
        for r in query_all(
            "SELECT document_name, is_ready FROM student_documents WHERE user_id = ?",
            (user_id,)
        )
    }

    # 4. Load scholarships
    scholarships = query_all(
        "SELECT id, name, deadline FROM scholarships "
        "WHERE is_active = 1 ORDER BY name"
    )

    docs_by_scholarship = {}

    for row in query_all(
        "SELECT scholarship_id, document_name "
        "FROM required_documents ORDER BY id"
    ):
        docs_by_scholarship.setdefault(
            row["scholarship_id"], []
        ).append(row["document_name"])

    # 5. Prepare checklist
    scholarship_list = []
    doc_map = {}

    for s in scholarships:
        if s["id"] not in relevant_ids:
            continue

        names = docs_by_scholarship.get(s["id"], [])

        reasons = []
        if s["id"] in saved_ids:
            reasons.append("Saved")
        if s["id"] in eligible_ids:
            reasons.append("Eligible")

        ready_count = sum(
            1 for n in names if ready_map.get(n)
        )

        total = len(names)
        percent = int(round(ready_count * 100 / total)) if total else 100

        scholarship_list.append({
            "id": s["id"],
            "name": s["name"],
            "dl": deadline_info(s["deadline"]),
            "reasons": reasons,
            "total": total,
            "ready_count": ready_count,
            "percent": percent,
            "missing": [
                n for n in names if not ready_map.get(n)
            ],
        })

        for n in names:
            doc_map.setdefault(n, []).append({
                "id": s["id"],
                "name": s["name"],
            })

    document_list = [
        {
            "name": n,
            "ready": ready_map.get(n, False),
            "needed_by": lst,
        }
        for n, lst in doc_map.items()
    ]

    document_list.sort(
        key=lambda d: (-len(d["needed_by"]), d["name"].lower())
    )

    total_docs = len(document_list)
    ready_docs = sum(1 for d in document_list if d["ready"])

    overall_percent = (
        int(round(ready_docs * 100 / total_docs))
        if total_docs else 0
    )

    return render_template(
        "documents/checklist.html",
        document_list=document_list,
        scholarship_list=scholarship_list,
        total_docs=total_docs,
        ready_docs=ready_docs,
        overall_percent=overall_percent,
    )


# ---------------------------------------------------------------
# TICK / UNTICK A DOCUMENT
# ---------------------------------------------------------------
@dashboard_bp.route("/documents/toggle", methods=["POST"])
@login_required
def toggle_document():
    name = request.form.get("document_name", "").strip()

    is_ready = (
        1 if request.form.get("is_ready") == "1" else 0
    )

    known = query_one(
        "SELECT 1 AS ok FROM required_documents WHERE document_name = ?",
        (name,)
    )

    if not name or known is None:
        flash("Unknown document.", "danger")
    else:
        execute_db(
            """INSERT INTO student_documents
               (user_id, document_name, is_ready)
               VALUES (?, ?, ?)
               ON CONFLICT (user_id, document_name)
               DO UPDATE SET is_ready = excluded.is_ready""",
            (g.user["id"], name, is_ready),
        )

    return redirect(url_for("dashboard.checklist"))
