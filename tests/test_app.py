
"""Backend tests; all tests use temporary SQLite files."""

import sqlite3
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

import database
from app import app


class ExpenseTrackerTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "test_expenses.sqlite"
        self.database_path_patch = patch.object(
            database, "DATABASE_PATH", self.database_path
        )
        self.database_path_patch.start()
        database.initialize_db()

        app.config.update(TESTING=True)
        self.client = app.test_client()

    def tearDown(self):
        self.database_path_patch.stop()
        self.temp_dir.cleanup()

    def add_expense(self, category="Food", amount=100, note="Lunch"):
        return self.client.post("/add_expense", json={
            "category": category,
            "amount": amount,
            "note": note,
        })

    def test_home_page_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Daily Expense Tracker", response.data)

    def test_set_budget_and_read_summary(self):
        response = self.client.post("/set_budget", json={"budget": 500})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_json()["success"])

        summary = self.client.get("/summary").get_json()
        self.assertEqual(summary["daily_budget"], 500.0)
        self.assertEqual(summary["total_spent"], 0.0)

    def test_invalid_budgets_are_rejected(self):
        for value in (None, "", "abc", "NaN", "Infinity", 0, -10, True):
            with self.subTest(value=value):
                response = self.client.post("/set_budget", json={"budget": value})
                self.assertEqual(response.status_code, 400)

    def test_add_expense_and_summary_total(self):
        response = self.add_expense("Food", 125.50, "Lunch")
        self.assertEqual(response.status_code, 201)

        summary = self.client.get("/summary").get_json()
        self.assertEqual(summary["total_spent"], 125.5)
        self.assertEqual(len(summary["expenses"]), 1)

    def test_invalid_expense_data_is_rejected(self):
        invalid_amounts = (None, "", "abc", "NaN", "Infinity", 0, -1, True)
        for value in invalid_amounts:
            with self.subTest(amount=value):
                response = self.add_expense("Food", value)
                self.assertEqual(response.status_code, 400)

        response = self.client.post(
            "/add_expense", json={"category": "  ", "amount": 10}
        )
        self.assertEqual(response.status_code, 400)

        response = self.client.post(
            "/add_expense", json={"category": "x" * 81, "amount": 10}
        )
        self.assertEqual(response.status_code, 400)

        response = self.client.post("/add_expense", json={
            "category": "Food", "amount": 10, "note": "n" * 301
        })
        self.assertEqual(response.status_code, 400)

    def test_category_and_date_filters(self):
        self.add_expense("Water", 20, "Bottle")
        self.add_expense("Food", 50, "Snack")
        today = date.today().isoformat()

        category_response = self.client.get("/all_expenses?category=wat")
        self.assertEqual(category_response.status_code, 200)
        category_records = category_response.get_json()["expenses"]
        self.assertEqual(len(category_records), 1)
        self.assertEqual(category_records[0]["category"], "Water")

        date_response = self.client.get(f"/all_expenses?date={today}")
        self.assertEqual(date_response.status_code, 200)
        self.assertEqual(len(date_response.get_json()["expenses"]), 2)

        invalid_date = self.client.get("/all_expenses?date=not-a-date")
        self.assertEqual(invalid_date.status_code, 400)

    def test_edit_and_delete_expense(self):
        created = self.add_expense("Travel", 75, "Bus")
        self.assertEqual(created.status_code, 201)
        expense = self.client.get("/all_expenses").get_json()["expenses"][0]
        expense_id = expense["id"]

        edited = self.client.put(f"/edit_expense/{expense_id}", json={
            "category": "Travel", "amount": 90, "note": "Train"
        })
        self.assertEqual(edited.status_code, 200)

        updated = self.client.get("/all_expenses").get_json()["expenses"][0]
        self.assertEqual(updated["amount"], 90.0)
        self.assertEqual(updated["note"], "Train")

        deleted = self.client.delete(f"/delete_expense/{expense_id}")
        self.assertEqual(deleted.status_code, 200)
        missing = self.client.delete(f"/delete_expense/{expense_id}")
        self.assertEqual(missing.status_code, 404)

    def test_old_budget_column_is_renamed_without_losing_rows(self):
        legacy_path = Path(self.temp_dir.name) / "legacy.sqlite"
        connection = sqlite3.connect(legacy_path)
        connection.execute("""
            CREATE TABLE budgets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                month TEXT NOT NULL UNIQUE,
                amount REAL NOT NULL CHECK(amount > 0)
            )
        """)
        connection.execute(
            "INSERT INTO budgets (month, amount) VALUES (?, ?)",
            ("2026-12-04", 500),
        )
        connection.commit()
        connection.close()

        with patch.object(database, "DATABASE_PATH", legacy_path):
            database.initialize_db()
            connection = sqlite3.connect(legacy_path)
            columns = [
                row[1] for row in connection.execute("PRAGMA table_info(budgets)")
            ]
            saved_row = connection.execute(
                "SELECT budget_date, amount FROM budgets"
            ).fetchone()
            connection.close()

        self.assertIn("budget_date", columns)
        self.assertNotIn("month", columns)
        self.assertEqual(saved_row, ("2026-12-04", 500.0))

    def test_health_check(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)

        result = response.get_json()
        self.assertEqual(result["status"], "healthy")
        self.assertEqual(result["database"], "connected")

    def test_security_headers(self):
        response = self.client.get("/")

        self.assertEqual(
            response.headers.get("X-Content-Type-Options"),
            "nosniff"
        )
        self.assertEqual(
            response.headers.get("X-Frame-Options"),
            "SAMEORIGIN"
        )
        self.assertEqual(
            response.headers.get("Referrer-Policy"),
            "strict-origin-when-cross-origin"
        )


if __name__ == "__main__":
    unittest.main()
