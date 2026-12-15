# app/db.py
# Helper functions to work with the SQLite database.

import sqlite3
from flask import g, current_app


def get_db():
    """Open a database connection (one per request) and reuse it."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        # Rows behave like dictionaries: row["email"]
        g.db.row_factory = sqlite3.Row
        # SQLite ignores foreign keys unless we switch them on
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(error=None):
    """Close the connection when the request ends."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query_all(sql, params=()):
    """Run a SELECT and return a list of rows."""
    return get_db().execute(sql, params).fetchall()


def query_one(sql, params=()):
    """Run a SELECT and return only the first row (or None)."""
    return get_db().execute(sql, params).fetchone()


def execute_db(sql, params=()):
    """Run INSERT / UPDATE / DELETE, save it, and return the new row id."""
    db = get_db()
    cursor = db.execute(sql, params)
    db.commit()
    return cursor.lastrowid


def init_app(app):
    """Tell Flask to close the database after every request."""
    app.teardown_appcontext(close_db)