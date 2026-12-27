from flask import Flask, request, redirect, url_for, render_template
import os
import sqlite3
from urllib.parse import urlparse

app = Flask(__name__)
DATA_DIR = os.environ.get("DATA_DIR", os.path.dirname(os.path.abspath(__file__)))
DATABASE = os.path.join(DATA_DIR, "submissions.db")


def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    os.makedirs(os.path.dirname(DATABASE), exist_ok=True)
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS submissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                reg_no TEXT NOT NULL,
                title TEXT NOT NULL,
                url TEXT NOT NULL
            )
        """)


def valid_url(value):
    try:
        parsed = urlparse(value.strip())
        return parsed.scheme in ("http", "https") and bool(parsed.netloc) and "." in parsed.netloc
    except ValueError:
        return False


@app.route("/", methods=["GET", "POST"])
def index():
    error = None
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        reg_no = request.form.get("reg_no", "").strip()
        title = request.form.get("title", "").strip()
        url = request.form.get("url", "").strip()

        if not all([name, reg_no, title, url]):
            error = "Fields missing."
        elif not valid_url(url):
            error = "Please enter a valid HTTP or HTTPS URL."
        else:
            with get_db() as db:
                db.execute(
                    "INSERT INTO submissions (name, reg_no, title, url) VALUES (?, ?, ?, ?)",
                    (name, reg_no, title, url)
                )
            return redirect(url_for("index"))

    with get_db() as db:
        submissions = db.execute("SELECT * FROM submissions ORDER BY id DESC").fetchall()
    return render_template("index.html", submissions=submissions, error=error)


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=False)
