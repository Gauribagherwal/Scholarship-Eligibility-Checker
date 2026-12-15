
from flask import Flask, render_template
from config import Config
import sqlite3

app = Flask(__name__)
app.config.from_object(Config)


def get_db_connection():
    conn = sqlite3.connect(Config.DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def home():
    conn = get_db_connection()

    scholarships = conn.execute(
        "SELECT * FROM scholarships"
    ).fetchall()

    conn.close()

    return render_template(
        "index.html",
        scholarships=scholarships
    )


if __name__ == "__main__":
    app.run(debug=True)
