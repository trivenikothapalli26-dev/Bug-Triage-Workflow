

import unittest
import tempfile
from unittest.mock import patch

from main import app, init_db
import main


class BugTriageWorkflowTests(unittest.TestCase):

    def setUp(self):
        self.temp_db = tempfile.NamedTemporaryFile(delete=False)
        self.temp_db.close()

        self.original_db_path = main.DB_PATH
        main.DB_PATH = self.temp_db.name

        init_db()

        app.config["TESTING"] = True
        self.client = app.test_client()

    def tearDown(self):
        main.DB_PATH = self.original_db_path

    def test_home_page_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_valid_bug_submission(self):
        response = self.client.post("/submit", data={
            "title": "Login button not working",
            "description": "Users cannot log in to the application.",
            "reporter": "Test User",
            "severity": "High"
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Login button not working", response.data)

    def test_invalid_bug_submission(self):
        response = self.client.post("/submit", data={
            "title": "",
            "description": "",
            "reporter": "",
            "severity": "High"
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)

    def test_duplicate_bug_submission(self):
        bug_data = {
            "title": "Payment page error",
            "description": "Payment page is not loading.",
            "reporter": "Test User",
            "severity": "Medium"
        }

        self.client.post("/submit", data=bug_data)

        response = self.client.post(
            "/submit",
            data=bug_data,
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"duplicate", response.data.lower())

    def test_health_endpoint(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)

    def test_mock_connector_retries_three_times(self):
        with main.get_db() as db:
            cursor = db.execute("""
                INSERT INTO bugs
                (fingerprint, title, description, reporter,
                 severity, priority, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                "retry-test",
                "Test failure",
                "Testing retry mechanism",
                "Test User",
                "High",
                "High",
                "Pending Approval"
            ))
            bug_id = cursor.lastrowid

        with patch("main.time.sleep"):
            result = main.run_mock_connector(
                "Test mock service",
                bug_id,
                simulate_failure=True
            )

        self.assertFalse(result)

        with main.get_db() as db:
            attempts = db.execute("""
                SELECT COUNT(*) FROM activity_logs
                WHERE bug_id = ? AND message LIKE '%: attempt %'
            """, (bug_id,)).fetchone()[0]

            failure_log = db.execute("""
                SELECT COUNT(*) FROM activity_logs
                WHERE bug_id = ?
                AND message LIKE '%failed after 3 attempts%'
            """, (bug_id,)).fetchone()[0]

        self.assertEqual(attempts, 3)
        self.assertEqual(failure_log, 1)

    def test_mock_connector_successful_execution(self):
        with main.get_db() as db:
            cursor = db.execute("""
                INSERT INTO bugs
                (fingerprint, title, description, reporter,
                 severity, priority, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                "success-test",
                "Test success",
                "Testing successful mock execution",
                "Test User",
                "High",
                "High",
                "Pending Approval"
            ))
            bug_id = cursor.lastrowid

        result = main.run_mock_connector(
            "Test mock service",
            bug_id,
            simulate_failure=False
        )

        self.assertTrue(result)

        with main.get_db() as db:
            attempts = db.execute("""
                SELECT COUNT(*) FROM activity_logs
                WHERE bug_id = ? AND message LIKE '%: attempt %'
            """, (bug_id,)).fetchone()[0]

            success_log = db.execute("""
                SELECT COUNT(*) FROM activity_logs
                WHERE bug_id = ?
                AND message LIKE '%mock action successful%'
            """, (bug_id,)).fetchone()[0]

        self.assertEqual(attempts, 1)
        self.assertEqual(success_log, 1)

    def test_mock_connector_recovers_on_retry(self):
        with main.get_db() as db:
            cursor = db.execute("""
                INSERT INTO bugs
                (fingerprint, title, description, reporter,
                 severity, priority, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                "recovery-test",
                "Test recovery",
                "Testing successful retry",
                "Test User",
                "High",
                "High",
                "Pending Approval"
            ))
            bug_id = cursor.lastrowid

        with patch("main.time.sleep"):
            result = main.run_mock_connector(
                "Test mock service",
                bug_id,
                simulate_recovery=True
            )

        self.assertTrue(result)

        with main.get_db() as db:
            attempts = db.execute("""
                SELECT COUNT(*) FROM activity_logs
                WHERE bug_id = ? AND message LIKE '%: attempt %'
            """, (bug_id,)).fetchone()[0]

            recovery_log = db.execute("""
                SELECT COUNT(*) FROM activity_logs
                WHERE bug_id = ?
                AND message LIKE '%recovered successfully%'
            """, (bug_id,)).fetchone()[0]

        self.assertEqual(attempts, 2)
        self.assertEqual(recovery_log, 1)


if __name__ == "__main__":
    unittest.main()
