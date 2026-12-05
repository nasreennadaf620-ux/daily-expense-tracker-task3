"""SQLite connection and database setup for Daily Expense Tracker."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parent / "expense_tracker.db"


@contextmanager
def get_db_connection():
    """Yield a database connection and always commit/rollback and close it."""
    connection = sqlite3.connect(str(DATABASE_PATH), timeout=10)
    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_db():
    """Create tables and safely migrate the old budget column name.

    Earlier versions stored daily dates in a column named ``month``. The
    migration renames it to ``budget_date`` without deleting existing rows.
    """
    with get_db_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                note TEXT,
                date TEXT NOT NULL
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS budgets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                budget_date TEXT NOT NULL UNIQUE,
                amount REAL NOT NULL CHECK(amount > 0)
            )
            """
        )

        budget_columns = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(budgets)").fetchall()
        }

        if "month" in budget_columns and "budget_date" not in budget_columns:
            connection.execute(
                "ALTER TABLE budgets RENAME COLUMN month TO budget_date"
            )

        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_expenses_date_id "
            "ON expenses(date DESC, id DESC)"
        )

        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_expenses_category "
            "ON expenses(category COLLATE NOCASE)"
        )
