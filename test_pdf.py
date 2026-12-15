
import os

from app.eligibility.engine import evaluate
from app.utils.pdf_report import build_eligibility_report

user = {
    "full_name": "Test Student",
    "email": "test@example.com"
}

profile = {
    "date_of_birth": "2004-05-10",
    "gender": "Male",
    "state": "Madhya Pradesh",
    "category": "OBC",
    "annual_family_income": 250000,
    "marks_percentage": 72.5,
    "course_name": "BCA",
    "course_level": "Undergraduate",
    "college_name": "Test College",
    "university_name": None,
}

DL_OPEN = {
    "display": "30 Dec 2026",
    "label": "28 days left",
    "badge": "success",
    "days_left": 28,
    "expired": False
}

DL_OLD = {
    "display": "01 Nov 2026",
    "label": "Expired",
    "badge": "danger",
    "days_left": -30,
    "expired": True
}


def make(name, dl, min_marks=None, max_income=None, level=None,
         categories=(), states=(), amount=10000):

    item = {
        "name": name,
        "provider": "Sample Scheme (Test Data)",
        "amount": amount,
        "amount_note": None,
        "is_sample_data": 1,
        "dl": dl,
        "min_marks_percent": min_marks,
        "max_family_income": max_income,
        "course_level": level,
    }

    item["result"] = evaluate(
        profile, item, list(categories), list(states)
    )

    return item


results = [
    make(
        "Sample Eligible Scholarship",
        DL_OPEN,
        min_marks=60,
        max_income=300000,
        amount=20000
    ),
    make(
        "Sample Expired Scholarship",
        DL_OLD,
        amount=5000
    ),
    make(
        "Sample Merit Scholarship",
        DL_OPEN,
        min_marks=75,
        amount=30000
    ),
    make(
        "Sample SC/ST Assistance",
        DL_OPEN,
        max_income=100000,
        categories=["SC", "ST"],
        states=["Maharashtra"],
        amount=40000
    ),
]

pdf = build_eligibility_report(user, profile, results)
data = pdf.read()

os.makedirs("reports", exist_ok=True)

path = os.path.join("reports", "test_report.pdf")

with open(path, "wb") as file:
    file.write(data)

print("PDF size in bytes:", len(data))
print("Starts with %PDF :", data[:4] == b"%PDF")
print("Saved to         :", path)
