
# app/scholarships/routes.py
# Scholarship list (search + filter), details, and save/unsave.

from datetime import date, datetime
from math import ceil

from flask import render_template, request, redirect, url_for, flash, g, abort

from app.scholarships import scholarships_bp
from app.db import query_all, query_one, execute_db
from app.utils.decorators import login_required
from app.auth.routes import is_safe_redirect
from app.constants import (
    INDIAN_STATES,
    CATEGORIES,
    COURSE_LEVELS,
    APPLICATION_STATUSES,
)

PER_PAGE = 6

SORT_OPTIONS = {
    "deadline": (
        "Deadline (nearest first)",
        "CASE WHEN s.deadline IS NULL OR s.deadline < date('now') THEN 1 ELSE 0 END, "
        "s.deadline ASC",
    ),
    "amount_high": ("Amount (high to low)", "s.amount IS NULL, s.amount DESC"),
    "amount_low": ("Amount (low to high)", "s.amount IS NULL, s.amount ASC"),
    "name": ("Name (A to Z)", "s.name COLLATE NOCASE ASC"),
}


def deadline_info(deadline_text):
    """Turn a deadline text into display text, a badge colour and days left."""
    if not deadline_text:
        return {
            "display": "Not announced",
            "label": "No deadline given",
            "badge": "secondary",
            "days_left": None,
            "expired": False,
        }

    deadline = datetime.strptime(deadline_text, "%Y-%m-%d").date()
    days_left = (deadline - date.today()).days
    display = deadline.strftime("%d %b %Y")

    if days_left < 0:
        return {
            "display": display,
            "label": "Expired",
            "badge": "danger",
            "days_left": days_left,
            "expired": True,
        }

    if days_left == 0:
        return {
            "display": display,
            "label": "Last day today",
            "badge": "danger",
            "days_left": 0,
            "expired": False,
        }

    if days_left <= 14:
        return {
            "display": display,
            "label": f"{days_left} days left",
            "badge": "warning",
            "days_left": days_left,
            "expired": False,
        }

    return {
        "display": display,
        "label": f"{days_left} days left",
        "badge": "success",
        "days_left": days_left,
        "expired": False,
    }


# LIST + SEARCH + FILTER
@scholarships_bp.route("/")
def list_scholarships():
    q = request.args.get("q", "").strip()[:100]
    category = request.args.get("category", "")
    state = request.args.get("state", "")
    level = request.args.get("level", "")
    sort = request.args.get("sort", "deadline")
    hide_expired = request.args.get("hide_expired") == "1"

    if category not in CATEGORIES:
        category = ""
    if state not in INDIAN_STATES:
        state = ""
    if level not in COURSE_LEVELS:
        level = ""
    if sort not in SORT_OPTIONS:
        sort = "deadline"

    try:
        page = max(1, int(request.args.get("page", 1)))
    except ValueError:
        page = 1

    where = ["s.is_active = 1"]
    params = []

    if q:
        where.append("(s.name LIKE ? OR s.provider LIKE ? OR s.description LIKE ?)")
        like = f"%{q}%"
        params += [like, like, like]

    if category:
        where.append(
            "(NOT EXISTS (SELECT 1 FROM scholarship_categories sc WHERE sc.scholarship_id = s.id) "
            "OR EXISTS (SELECT 1 FROM scholarship_categories sc "
            "WHERE sc.scholarship_id = s.id AND sc.category = ?))"
        )
        params.append(category)

    if state:
        where.append(
            "(NOT EXISTS (SELECT 1 FROM scholarship_states ss WHERE ss.scholarship_id = s.id) "
            "OR EXISTS (SELECT 1 FROM scholarship_states ss "
            "WHERE ss.scholarship_id = s.id AND ss.state = ?))"
        )
        params.append(state)

    if level:
        where.append("(s.course_level IS NULL OR s.course_level = ?)")
        params.append(level)

    if hide_expired:
        where.append("(s.deadline IS NULL OR s.deadline >= date('now'))")

    where_sql = " AND ".join(where)
    order_sql = SORT_OPTIONS[sort][1]

    total = query_one(
        f"SELECT COUNT(*) AS total FROM scholarships s WHERE {where_sql}", params
    )["total"]

    pages = max(1, ceil(total / PER_PAGE))
    page = min(page, pages)
    offset = (page - 1) * PER_PAGE

    rows = query_all(
        f"""SELECT s.*,
               (SELECT group_concat(category, ', ') FROM scholarship_categories
                 WHERE scholarship_id = s.id) AS category_list,
               (SELECT group_concat(state, ', ') FROM scholarship_states
                 WHERE scholarship_id = s.id) AS state_list
            FROM scholarships s
            WHERE {where_sql}
            ORDER BY {order_sql}
            LIMIT ? OFFSET ?""",
        params + [PER_PAGE, offset],
    )

    scholarships = []
    for row in rows:
        item = dict(row)
        item["dl"] = deadline_info(row["deadline"])
        scholarships.append(item)

    saved_ids = set()
    if g.user:
        saved_rows = query_all(
            "SELECT scholarship_id FROM saved_scholarships WHERE user_id = ?",
            (g.user["id"],),
        )
        saved_ids = {r["scholarship_id"] for r in saved_rows}

    filters = {}
    if q:
        filters["q"] = q
    if category:
        filters["category"] = category
    if state:
        filters["state"] = state
    if level:
        filters["level"] = level
    if sort != "deadline":
        filters["sort"] = sort
    if hide_expired:
        filters["hide_expired"] = "1"

    return render_template(
        "scholarships/list.html",
        scholarships=scholarships,
        saved_ids=saved_ids,
        total=total,
        page=page,
        pages=pages,
        filters=filters,
        q=q,
        category=category,
        state=state,
        level=level,
        sort=sort,
        hide_expired=hide_expired,
        categories=CATEGORIES,
        states=INDIAN_STATES,
        course_levels=COURSE_LEVELS,
        sort_options=SORT_OPTIONS,
    )


# DETAILS PAGE
@scholarships_bp.route("/<int:scholarship_id>")
def detail(scholarship_id):
    row = query_one(
        "SELECT * FROM scholarships WHERE id = ? AND is_active = 1",
        (scholarship_id,),
    )
    if row is None:
        abort(404)

    categories = [
        r["category"]
        for r in query_all(
            "SELECT category FROM scholarship_categories "
            "WHERE scholarship_id = ? ORDER BY category",
            (scholarship_id,),
        )
    ]

    states = [
        r["state"]
        for r in query_all(
            "SELECT state FROM scholarship_states "
            "WHERE scholarship_id = ? ORDER BY state",
            (scholarship_id,),
        )
    ]

    documents = [
        r["document_name"]
        for r in query_all(
            "SELECT document_name FROM required_documents "
            "WHERE scholarship_id = ? ORDER BY id",
            (scholarship_id,),
        )
    ]

    is_saved = False
    application = None

    if g.user:
        is_saved = query_one(
            "SELECT id FROM saved_scholarships "
            "WHERE user_id = ? AND scholarship_id = ?",
            (g.user["id"], scholarship_id),
        ) is not None

        application = query_one(
            "SELECT * FROM applications "
            "WHERE user_id = ? AND scholarship_id = ?",
            (g.user["id"], scholarship_id),
        )

    return render_template(
        "scholarships/detail.html",
        s=row,
        dl=deadline_info(row["deadline"]),
        categories=categories,
        states=states,
        documents=documents,
        is_saved=is_saved,
        application=application,
        statuses=APPLICATION_STATUSES,
    )


# SAVE / UNSAVE
@scholarships_bp.route("/<int:scholarship_id>/save", methods=["POST"])
@login_required
def toggle_save(scholarship_id):
    scholarship = query_one(
        "SELECT id, name FROM scholarships WHERE id = ? AND is_active = 1",
        (scholarship_id,),
    )
    if scholarship is None:
        abort(404)

    existing = query_one(
        "SELECT id FROM saved_scholarships "
        "WHERE user_id = ? AND scholarship_id = ?",
        (g.user["id"], scholarship_id),
    )

    if existing:
        execute_db(
            "DELETE FROM saved_scholarships WHERE id = ?",
            (existing["id"],),
        )
        flash(f"Removed from saved: {scholarship['name']}", "info")
    else:
        execute_db(
            "INSERT INTO saved_scholarships (user_id, scholarship_id) "
            "VALUES (?, ?)",
            (g.user["id"], scholarship_id),
        )
        flash(f"Saved: {scholarship['name']}", "success")

    next_page = request.form.get("next")
    if is_safe_redirect(next_page):
        return redirect(next_page)

    return redirect(
        url_for("scholarships.detail", scholarship_id=scholarship_id)
    )
