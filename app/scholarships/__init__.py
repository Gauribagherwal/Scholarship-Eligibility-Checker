# app/scholarships/__init__.py
from flask import Blueprint

scholarships_bp = Blueprint("scholarships", __name__, url_prefix="/scholarships")

from app.scholarships import routes  # noqa: E402,F401