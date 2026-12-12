

import os
import sqlite3
import hashlib
import time
from contextlib import contextmanager

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    jsonify
)


app = Flask(__name__)
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "bugflow-local-development-key"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "bug_triage.db")


# DATABASE CONNECTION

@contextmanager
def get_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row

    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


# DATABASE INITIALIZATION

def init_db():
    with get_db() as db:

        db.execute("""
            CREATE TABLE IF NOT EXISTS bugs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fingerprint TEXT UNIQUE,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                reporter TEXT NOT NULL,
                severity TEXT NOT NULL,
                priority TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bug_id INTEGER,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (bug_id) REFERENCES bugs(id)
            )
        """)


# ACTIVITY LOGGING

def log_event(bug_id, message):
    with get_db() as db:
        db.execute("""
            INSERT INTO activity_logs (bug_id, message)
            VALUES (?, ?)
        """, (bug_id, message))


# PRIORITY CLASSIFICATION

def classify_priority(severity):
    allowed = ["Critical", "High", "Medium", "Low"]

    if severity not in allowed:
        return "Medium"

    return severity


# DUPLICATE DETECTION

def generate_fingerprint(title, description):
    text = (
        title.strip().lower()
        + "|"
        + description.strip().lower()
    )

    return hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()


# MOCK CONNECTOR WITH RETRIES AND RECOVERY

def run_mock_connector(
    service_name,
    bug_id,
    simulate_failure=False,
    simulate_recovery=False
):
    max_attempts = 3

    for attempt in range(1, max_attempts + 1):

        try:
            log_event(
                bug_id,
                f"{service_name}: attempt {attempt}"
            )

            if simulate_failure or (
                simulate_recovery and attempt == 1
            ):
                raise ConnectionError(
                    "Simulated temporary failure"
                )

            log_event(
                bug_id,
                f"{service_name}: mock action successful"
            )

            if simulate_recovery and attempt > 1:
                log_event(
                    bug_id,
                    f"{service_name}: recovered successfully on attempt {attempt}"
                )

            return True

        except ConnectionError as error:

            log_event(
                bug_id,
                f"{service_name}: {error}"
            )

            if attempt < max_attempts:
                time.sleep(1)

    log_event(
        bug_id,
        f"{service_name}: failed after {max_attempts} attempts"
    )

    return False


# DASHBOARD

@app.route("/")
def index():

    with get_db() as db:

        bugs = db.execute("""
            SELECT * FROM bugs
            ORDER BY id DESC
        """).fetchall()

        logs = db.execute("""
            SELECT * FROM activity_logs
            ORDER BY id DESC
            LIMIT 50
        """).fetchall()

        stats = {
            "total": db.execute(
                "SELECT COUNT(*) FROM bugs"
            ).fetchone()[0],

            "pending": db.execute(
                "SELECT COUNT(*) FROM bugs WHERE status = ?",
                ("Pending Approval",)
            ).fetchone()[0],

            "approved": db.execute(
                "SELECT COUNT(*) FROM bugs WHERE status = ?",
                ("Approved",)
            ).fetchone()[0],

            "rejected": db.execute(
                "SELECT COUNT(*) FROM bugs WHERE status = ?",
                ("Rejected",)
            ).fetchone()[0]
        }

    return render_template(
        "index.html",
        bugs=bugs,
        logs=logs,
        stats=stats
    )


# SUBMIT BUG

@app.route("/submit", methods=["POST"])
def submit_bug():

    title = request.form.get("title", "").strip()
    description = request.form.get(
        "description", ""
    ).strip()
    reporter = request.form.get(
        "reporter", ""
    ).strip()
    severity = request.form.get(
        "severity", "Medium"
    ).strip()

    if not title or not description or not reporter:
        flash(
            "Please enter bug title and Description",
            "error"
        )
        return redirect(url_for("index"))

    if severity not in ["Critical", "High", "Medium", "Low"]:
        flash("Invalid severity selected.", "error")
        return redirect(url_for("index"))

    fingerprint = generate_fingerprint(
        title,
        description
    )

    priority = classify_priority(severity)

    with get_db() as db:

        existing = db.execute("""
            SELECT id FROM bugs
            WHERE fingerprint = ?
        """, (fingerprint,)).fetchone()

        if existing:
            flash(
                "Duplicate bug report detected.",
                "warning"
            )
            return redirect(url_for("index"))

        cursor = db.execute("""
            INSERT INTO bugs (
                fingerprint,
                title,
                description,
                reporter,
                severity,
                priority,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            fingerprint,
            title,
            description,
            reporter,
            severity,
            priority,
            "Pending Approval"
        ))

        bug_id = cursor.lastrowid

    log_event(bug_id, "Bug report received")
    log_event(bug_id, "Input validation successful")
    log_event(
        bug_id,
        f"Bug classified as {priority} priority"
    )
    log_event(bug_id, "Bug added to mock review queue")
    log_event(bug_id, "Waiting for human approval")

    flash("Bug report submitted successfully.", "success")

    return redirect(url_for("index"))


# APPROVE BUG

@app.route("/approve/<int:bug_id>", methods=["POST"])
def approve_bug(bug_id):

    with get_db() as db:

        bug = db.execute("""
            SELECT * FROM bugs WHERE id = ?
        """, (bug_id,)).fetchone()

        if bug is None:
            flash("Bug report not found.", "error")
            return redirect(url_for("index"))

        if bug["status"] != "Pending Approval":
            flash("This bug has already been reviewed.", "warning")
            return redirect(url_for("index"))

        db.execute("""
            UPDATE bugs
            SET status = ?
            WHERE id = ?
        """, ("Approved", bug_id))

    log_event(bug_id, "Human approval received")

    simulate_failure = (
        request.form.get("simulate_failure") == "yes"
    )

    notification_success = run_mock_connector(
        "Mock notification service",
        bug_id,
        simulate_failure=simulate_failure
    )

    tracker_success = run_mock_connector(
        "Mock issue-tracking service",
        bug_id,
        simulate_failure=simulate_failure
    )

    if notification_success and tracker_success:
        log_event(
            bug_id,
            "Mock workflow completed successfully"
        )
        flash(
            "Bug approved. Mock actions completed successfully.",
            "success"
        )
    else:
        log_event(
            bug_id,
            "Action Failed: one or more mock services failed after retries"
        )
        flash(
            "Bug approved, but a mock service failed after retries.",
            "warning"
        )

    return redirect(url_for("index"))


# REJECT BUG

@app.route("/reject/<int:bug_id>", methods=["POST"])
def reject_bug(bug_id):

    with get_db() as db:

        bug = db.execute("""
            SELECT * FROM bugs WHERE id = ?
        """, (bug_id,)).fetchone()

        if bug is None:
            flash("Bug report not found.", "error")
            return redirect(url_for("index"))

        if bug["status"] != "Pending Approval":
            flash("This bug has already been reviewed.", "warning")
            return redirect(url_for("index"))

        db.execute("""
            UPDATE bugs
            SET status = ?
            WHERE id = ?
        """, ("Rejected", bug_id))

    log_event(
        bug_id,
        "Human rejected the bug report"
    )

    flash("Bug report rejected.", "success")

    return redirect(url_for("index"))


# HEALTH CHECK

@app.route("/health")
def health():

    return jsonify({
        "application": "Bug Triage Workflow",
        "status": "healthy"
    }), 200


# INITIALIZE DATABASE

init_db()


if __name__ == "__main__":
    app.run(debug=False)
