
"""Backup utility for Daily Expense Tracker."""

import getpass
import json
import sqlite3
from datetime import datetime
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

BASE_DIR = Path(__file__).resolve().parent
SOURCE_DB = BASE_DIR / "expense_tracker.db"
BACKUP_DIR = BASE_DIR / "database_backups"


def create_sqlite_backup():
    """Create a local SQLite database backup."""
    if not SOURCE_DB.exists():
        print("SQLite database not found. No backup created.")
        return

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = BACKUP_DIR / f"expense_backup_{timestamp}.db"

    with sqlite3.connect(SOURCE_DB) as source:
        with sqlite3.connect(backup_file) as destination:
            source.backup(destination)

    print(f"SQLite backup created: {backup_file}")


def create_postgres_backup(connection_string):
    """Export Neon PostgreSQL expense and budget data to a JSON backup."""
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = BACKUP_DIR / f"postgres_backup_{timestamp}.json"

    try:
        with psycopg.connect(
            connection_string,
            row_factory=dict_row,
            connect_timeout=10,
        ) as connection:

            # Read both tables from one consistent database snapshot.
            connection.execute(
                "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
            )

            expenses = connection.execute(
                "SELECT id, category, amount, note, date "
                "FROM expenses ORDER BY id"
            ).fetchall()

            budgets = connection.execute(
                "SELECT id, budget_date, amount "
                "FROM budgets ORDER BY id"
            ).fetchall()

        backup_data = {
            "backup_type": "Daily Expense Tracker PostgreSQL data export",
            "created_at": datetime.now().astimezone().isoformat(),
            "tables": {
                "expenses": expenses,
                "budgets": budgets,
            },
        }

        with backup_file.open("w", encoding="utf-8") as file:
            json.dump(backup_data, file, indent=4, default=str)

        print(f"PostgreSQL data backup created: {backup_file}")

    except (psycopg.Error, OSError) as error:
        print(
            "PostgreSQL backup failed. Check the connection details "
            f"and backup folder. Error type: {type(error).__name__}"
        )


if __name__ == "__main__":
    print("Daily Expense Tracker Backup")
    print("1. Back up local SQLite database")
    print("2. Back up Neon PostgreSQL database")

    choice = input("Choose an option (1 or 2): ").strip()

    if choice == "1":
        create_sqlite_backup()

    elif choice == "2":
        connection_string = getpass.getpass(
            "Enter Neon DATABASE_URL (input will be hidden): "
        ).strip()

        if connection_string:
            create_postgres_backup(connection_string)
        else:
            print("No connection string entered. Backup cancelled.")

    else:
        print("Invalid option. Please choose 1 or 2.")
