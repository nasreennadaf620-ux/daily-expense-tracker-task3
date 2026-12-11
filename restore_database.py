"""Safely restore a PostgreSQL JSON backup into a disposable test database.

This utility is intentionally destructive to the selected target database:
it replaces the rows in the expenses and budgets tables. Use only with the
dedicated Neon `restore-test` branch, never production or staging.
"""

import getpass
import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
BACKUP_DIR = BASE_DIR / "database_backups"


def latest_backup():
    """Return the newest PostgreSQL JSON backup, if one exists."""
    files = sorted(
        BACKUP_DIR.glob("postgres_backup_*.json"),
        key=lambda item: item.stat().st_mtime,
        reverse=True,
    )
    return files[0] if files else None


def validate_backup_data(data):
    """Validate the JSON export before connecting to or changing a database."""
    if not isinstance(data, dict) or not isinstance(data.get("tables"), dict):
        raise ValueError("Backup file has an invalid structure.")

    tables = data["tables"]
    if not isinstance(tables.get("expenses"), list) or not isinstance(
        tables.get("budgets"), list
    ):
        raise ValueError("Backup must contain expenses and budgets lists.")

    for row in tables["expenses"]:
        if not isinstance(row, dict):
            raise ValueError("An expense record is not an object.")
        required = {"id", "category", "amount", "note", "date"}
        if not required.issubset(row):
            raise ValueError("An expense record is missing required fields.")
        if isinstance(row["id"], bool) or not isinstance(row["id"], int) or row["id"] < 1:
            raise ValueError("An expense record has an invalid ID.")
        if not isinstance(row["category"], str) or not row["category"].strip():
            raise ValueError("An expense record has an invalid category.")
        if isinstance(row["amount"], bool) or not isinstance(row["amount"], (int, float)) or row["amount"] <= 0:
            raise ValueError("An expense record has an invalid amount.")
        if not isinstance(row["date"], str) or not row["date"]:
            raise ValueError("An expense record has an invalid date.")
        if row["note"] is not None and not isinstance(row["note"], str):
            raise ValueError("An expense record has an invalid note.")

    for row in tables["budgets"]:
        if not isinstance(row, dict):
            raise ValueError("A budget record is not an object.")
        required = {"id", "budget_date", "amount"}
        if not required.issubset(row):
            raise ValueError("A budget record is missing required fields.")
        if isinstance(row["id"], bool) or not isinstance(row["id"], int) or row["id"] < 1:
            raise ValueError("A budget record has an invalid ID.")
        if not isinstance(row["budget_date"], str) or not row["budget_date"]:
            raise ValueError("A budget record has an invalid date.")
        if isinstance(row["amount"], bool) or not isinstance(row["amount"], (int, float)) or row["amount"] <= 0:
            raise ValueError("A budget record has an invalid amount.")

    return len(tables["expenses"]), len(tables["budgets"])


def restore_postgres(connection_string, backup_data):
    """Replace target table rows with validated backup rows in one transaction."""
    import psycopg
    from psycopg.rows import dict_row

    expected_expenses, expected_budgets = validate_backup_data(backup_data)

    with psycopg.connect(
        connection_string,
        row_factory=dict_row,
        connect_timeout=10,
    ) as connection:
        # Confirm the expected application schema exists before destructive work.
        schema = connection.execute(
            "SELECT to_regclass('public.expenses') AS expenses_table, "
            "to_regclass('public.budgets') AS budgets_table"
        ).fetchone()
        if not schema["expenses_table"] or not schema["budgets_table"]:
            raise RuntimeError(
                "The target database does not contain the app tables. "
                "Start the app once on the restore-test branch to initialize them."
            )

        before = connection.execute(
            "SELECT (SELECT COUNT(*) FROM expenses) AS expenses, "
            "(SELECT COUNT(*) FROM budgets) AS budgets"
        ).fetchone()

        # TRUNCATE is transactional in PostgreSQL. If an insert fails, the
        # connection context rolls the entire operation back.
        connection.execute("TRUNCATE TABLE expenses, budgets RESTART IDENTITY")

        for row in backup_data["tables"]["expenses"]:
            connection.execute(
                """
                INSERT INTO expenses (id, category, amount, note, date)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    row["id"], row["category"], row["amount"],
                    row["note"], row["date"],
                ),
            )

        for row in backup_data["tables"]["budgets"]:
            connection.execute(
                """
                INSERT INTO budgets (id, budget_date, amount)
                VALUES (%s, %s, %s)
                """,
                (row["id"], row["budget_date"], row["amount"]),
            )

        # Keep generated IDs working after importing explicit original IDs.
        connection.execute(
            """
            SELECT setval(
                pg_get_serial_sequence('expenses', 'id'),
                COALESCE(MAX(id), 1),
                MAX(id) IS NOT NULL
            ) FROM expenses
            """
        )
        connection.execute(
            """
            SELECT setval(
                pg_get_serial_sequence('budgets', 'id'),
                COALESCE(MAX(id), 1),
                MAX(id) IS NOT NULL
            ) FROM budgets
            """
        )

        after = connection.execute(
            "SELECT (SELECT COUNT(*) FROM expenses) AS expenses, "
            "(SELECT COUNT(*) FROM budgets) AS budgets"
        ).fetchone()

        if after["expenses"] != expected_expenses or after["budgets"] != expected_budgets:
            raise RuntimeError("Restore verification failed; transaction will be rolled back.")

    return {
        "before": dict(before),
        "after": dict(after),
        "expected": {
            "expenses": expected_expenses,
            "budgets": expected_budgets,
        },
    }


def main():
    backup_file = latest_backup()
    if backup_file is None:
        print("No postgres_backup_*.json file was found in database_backups.")
        print("Create a PostgreSQL backup first.")
        return 1

    print("Daily Expense Tracker — PostgreSQL Restore Test")
    print(f"Backup file: {backup_file}")
    print("WARNING: This replaces all expenses and budgets in the target database.")
    print("Use ONLY the dedicated Neon restore-test branch. Never use production.")
    answer = input("Type RESTORE-TEST to confirm the selected target branch: ").strip()
    if answer != "RESTORE-TEST":
        print("Restore cancelled. No database changes were made.")
        return 1

    try:
        with backup_file.open("r", encoding="utf-8") as file:
            backup_data = json.load(file)
        expense_count, budget_count = validate_backup_data(backup_data)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(f"Backup validation failed: {error}")
        return 1

    print(f"Validated backup: {expense_count} expenses, {budget_count} budgets.")
    print("Paste the restore-test branch DATABASE_URL at the next prompt.")
    print("The input is hidden by design; after pasting, press Enter.")
    connection_string = getpass.getpass("Restore-test DATABASE_URL: ").strip()
    if not connection_string:
        print("No connection string entered. Restore cancelled.")
        return 1

    try:
        result = restore_postgres(connection_string, backup_data)
    except Exception as error:
        print(f"Restore failed: {type(error).__name__}: {error}")
        print("The database transaction was not committed.")
        return 1

    print("Restore completed and verified.")
    print(f"Before: {result['before']}")
    print(f"After:  {result['after']}")
    print("The restore-test database now matches the JSON backup row counts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
