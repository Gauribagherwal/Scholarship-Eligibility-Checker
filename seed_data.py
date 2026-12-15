# seed_data.py
# Adds SAMPLE scholarships for testing. Run:  python seed_data.py
# All records are labelled as SAMPLE DATA and are NOT verified government data.

import sqlite3
from datetime import date, timedelta

from config import Config

NOTE = ("SAMPLE DATA for testing only. Not verified. "
        "Confirm all details on the official portal before applying.")
PORTAL = "https://scholarships.gov.in"   # general National Scholarship Portal home page

COMMON_DOCS = [
    "Aadhaar Card", "Passport Size Photograph", "Previous Year Marksheet",
    "Bank Passbook (first page)",
]

SAMPLES = [
    {
        "name": "Sample Merit Scholarship for Undergraduates",
        "provider": "Sample Central Scheme (Test Data)",
        "description": "A test scholarship that rewards good marks. Used to test the marks rule.",
        "amount": 20000, "amount_note": None,
        "summary": "Undergraduate students with at least 75% marks. No income limit.",
        "min_marks": 75, "max_income": None, "level": "Undergraduate",
        "days": 45, "categories": [], "states": [],
        "docs": COMMON_DOCS + ["Admission Proof / College ID"],
    },
    {
        "name": "Sample Low-Income Support Grant",
        "provider": "Sample Central Scheme (Test Data)",
        "description": "A test grant for students from low-income families. Tests the income rule.",
        "amount": 12000, "amount_note": None,
        "summary": "Family income up to Rs 2,50,000 and at least 50% marks. Any course level.",
        "min_marks": 50, "max_income": 250000, "level": None,
        "days": 30, "categories": [], "states": [],
        "docs": COMMON_DOCS + ["Income Certificate"],
    },
    {
        "name": "Sample SC/ST Education Assistance",
        "provider": "Sample Central Scheme (Test Data)",
        "description": "A test scheme for SC and ST students. Tests the category rule.",
        "amount": 30000, "amount_note": None,
        "summary": "SC or ST students, family income up to Rs 4,50,000, at least 50% marks.",
        "min_marks": 50, "max_income": 450000, "level": None,
        "days": 60, "categories": ["SC", "ST"], "states": [],
        "docs": COMMON_DOCS + ["Caste Certificate", "Income Certificate"],
    },
    {
        "name": "Sample OBC Student Aid",
        "provider": "Sample Central Scheme (Test Data)",
        "description": "A test scheme for OBC students.",
        "amount": 25000, "amount_note": None,
        "summary": "OBC students, family income up to Rs 6,00,000, at least 55% marks.",
        "min_marks": 55, "max_income": 600000, "level": None,
        "days": 50, "categories": ["OBC"], "states": [],
        "docs": COMMON_DOCS + ["Caste Certificate", "Income Certificate"],
    },
    {
        "name": "Sample EWS Excellence Award",
        "provider": "Sample Central Scheme (Test Data)",
        "description": "A test award for EWS students with good marks.",
        "amount": 15000, "amount_note": None,
        "summary": "EWS students, family income up to Rs 8,00,000, at least 65% marks.",
        "min_marks": 65, "max_income": 800000, "level": None,
        "days": 20, "categories": ["EWS"], "states": [],
        "docs": COMMON_DOCS + ["EWS Certificate", "Income Certificate"],
    },
    {
        "name": "Sample Madhya Pradesh State Merit Award",
        "provider": "Sample State Scheme (Test Data)",
        "description": "A test state-level award. Tests the state rule.",
        "amount": 18000, "amount_note": None,
        "summary": "Students of Madhya Pradesh, family income up to Rs 5,00,000, at least 70% marks.",
        "min_marks": 70, "max_income": 500000, "level": None,
        "days": 5, "categories": [], "states": ["Madhya Pradesh"],
        "docs": COMMON_DOCS + ["Domicile Certificate", "Income Certificate"],
    },
    {
        "name": "Sample Western States Regional Scholarship",
        "provider": "Sample State Scheme (Test Data)",
        "description": "A test scholarship open to students from more than one state.",
        "amount": 22000, "amount_note": None,
        "summary": "Students of Maharashtra or Gujarat, income up to Rs 4,00,000, at least 60% marks.",
        "min_marks": 60, "max_income": 400000, "level": None,
        "days": 70, "categories": [], "states": ["Maharashtra", "Gujarat"],
        "docs": COMMON_DOCS + ["Domicile Certificate", "Income Certificate"],
    },
    {
        "name": "Sample Postgraduate Research Support",
        "provider": "Sample University Fund (Test Data)",
        "description": "A test scheme for postgraduate students. Tests the course level rule.",
        "amount": 40000, "amount_note": None,
        "summary": "Postgraduate students, income up to Rs 10,00,000, at least 70% marks.",
        "min_marks": 70, "max_income": 1000000, "level": "Postgraduate",
        "days": 90, "categories": [], "states": [],
        "docs": COMMON_DOCS + ["Graduation Marksheet", "Admission Proof / College ID"],
    },
    {
        "name": "Sample Diploma Student Support",
        "provider": "Sample Technical Board (Test Data)",
        "description": "A test scheme for diploma students.",
        "amount": 10000, "amount_note": None,
        "summary": "Diploma students, income up to Rs 3,00,000, at least 50% marks.",
        "min_marks": 50, "max_income": 300000, "level": "Diploma",
        "days": 40, "categories": [], "states": [],
        "docs": COMMON_DOCS + ["Income Certificate"],
    },
    {
        "name": "Sample Top Achiever Award",
        "provider": "Sample Private Trust (Test Data)",
        "description": "A test award for very high scorers. No income or category rule.",
        "amount": 50000, "amount_note": None,
        "summary": "Any student with at least 90% marks.",
        "min_marks": 90, "max_income": None, "level": None,
        "days": 100, "categories": [], "states": [],
        "docs": COMMON_DOCS,
    },
    {
        "name": "Sample Open Book Grant (Expired Example)",
        "provider": "Sample Private Trust (Test Data)",
        "description": "A test record with a deadline in the past, to test the Expired label.",
        "amount": None, "amount_note": "Amount varies (sample)",
        "summary": "Open to all students. No marks or income rule.",
        "min_marks": None, "max_income": None, "level": None,
        "days": -20, "categories": [], "states": [],
        "docs": ["Aadhaar Card", "College ID Card"],
    },
]


def seed():
    connection = sqlite3.connect(Config.DATABASE)
    connection.execute("PRAGMA foreign_keys = ON")

    # Remove old sample records (child rows are removed automatically)
    connection.execute("DELETE FROM scholarships WHERE is_sample_data = 1")

    for item in SAMPLES:
        deadline = None
        if item["days"] is not None:
            deadline = (date.today() + timedelta(days=item["days"])).isoformat()

        cursor = connection.execute(
            """INSERT INTO scholarships
                   (name, provider, description, amount, amount_note, eligibility_summary,
                    min_marks_percent, max_family_income, course_level, deadline,
                    official_link, is_sample_data, is_verified, source_note)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 0, ?)""",
            (item["name"], item["provider"], item["description"], item["amount"],
             item["amount_note"], item["summary"], item["min_marks"], item["max_income"],
             item["level"], deadline, PORTAL, NOTE),
        )
        sid = cursor.lastrowid

        connection.executemany(
            "INSERT INTO scholarship_categories (scholarship_id, category) VALUES (?, ?)",
            [(sid, c) for c in item["categories"]],
        )
        connection.executemany(
            "INSERT INTO scholarship_states (scholarship_id, state) VALUES (?, ?)",
            [(sid, s) for s in item["states"]],
        )
        connection.executemany(
            "INSERT INTO required_documents (scholarship_id, document_name) VALUES (?, ?)",
            [(sid, d) for d in item["docs"]],
        )

    connection.commit()
    total = connection.execute("SELECT COUNT(*) FROM scholarships").fetchone()[0]
    connection.close()
    print(f"Done. {len(SAMPLES)} SAMPLE scholarships added. Total in database: {total}")


if __name__ == "__main__":
    seed()