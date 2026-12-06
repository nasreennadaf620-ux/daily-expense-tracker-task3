
import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
SOURCE_DB = BASE_DIR / "expense_tracker.db"
BACKUP_DIR = BASE_DIR / "database_backups"

def create_backup():
    if not SOURCE_DB.exists():
        print("Database not found. No backup created.")
        return

    BACKUP_DIR.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = BACKUP_DIR / f"expense_backup_{timestamp}.db"

    with sqlite3.connect(SOURCE_DB) as source:
        with sqlite3.connect(backup_file) as destination:
            source.backup(destination)

    print(f"Backup created: {backup_file.name}")

if __name__ == "__main__":
    create_backup()
