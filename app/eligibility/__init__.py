
# app/eligibility/__init__.py

from flask import Blueprint

eligibility_bp = Blueprint(
    "eligibility",
    __name__,
    url_prefix="/eligibility"
)

from app.eligibility import routes
