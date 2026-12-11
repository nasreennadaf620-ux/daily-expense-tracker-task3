"""Unit tests for backup JSON validation (no live database required)."""

import unittest

from restore_database import validate_backup_data


class RestoreBackupValidationTests(unittest.TestCase):
    def setUp(self):
        self.valid = {
            "backup_type": "Daily Expense Tracker PostgreSQL data export",
            "created_at": "2026-12-10T12:00:00+05:30",
            "tables": {
                "expenses": [{
                    "id": 1, "category": "Food", "amount": 125.5,
                    "note": "Lunch", "date": "2026-12-10"
                }],
                "budgets": [{
                    "id": 1, "budget_date": "2026-12-10", "amount": 500
                }],
            },
        }

    def test_valid_backup_returns_table_counts(self):
        self.assertEqual(validate_backup_data(self.valid), (1, 1))

    def test_missing_table_is_rejected(self):
        data = {"tables": {"expenses": []}}
        with self.assertRaises(ValueError):
            validate_backup_data(data)

    def test_non_positive_expense_is_rejected(self):
        self.valid["tables"]["expenses"][0]["amount"] = 0
        with self.assertRaises(ValueError):
            validate_backup_data(self.valid)

    def test_invalid_expense_id_is_rejected(self):
        self.valid["tables"]["expenses"][0]["id"] = True
        with self.assertRaises(ValueError):
            validate_backup_data(self.valid)

    def test_missing_budget_field_is_rejected(self):
        self.valid["tables"]["budgets"][0].pop("budget_date")
        with self.assertRaises(ValueError):
            validate_backup_data(self.valid)


if __name__ == "__main__":
    unittest.main()
