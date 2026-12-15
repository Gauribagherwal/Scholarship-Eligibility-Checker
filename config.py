import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "change-this-secret-key-before-submission"
    )

    DATABASE = os.path.join(BASE_DIR, "instance", "scholarship.db")

    SCHEMA_FILE = os.path.join(BASE_DIR, "schema.sql")

    REPORTS_FOLDER = os.path.join(BASE_DIR, "reports")

    MAIL_SERVER = "smtp.gmail.com"
    MAIL_PORT = 587
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", "")
