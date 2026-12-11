# Database Backup and Restore Procedure

## 1. Local SQLite backup

Run `python backup_database.py` and choose option `1`. The script creates a timestamped SQLite database copy in `database_backups/`.

## 2. Neon PostgreSQL data export

Run `python backup_database.py` and choose option `2`. Provide the Neon connection string for the source environment when prompted. The script exports the `expenses` and `budgets` tables from one repeatable-read, read-only snapshot into a timestamped JSON file in `database_backups/`.

The connection-string prompt uses hidden input. Pasted or typed characters will not appear on screen; paste the URL and press Enter. Never commit a connection string or share it in screenshots.

## 3. Restore and recovery test

The repository includes `restore_database.py`. It selects the newest `postgres_backup_*.json` file, validates its structure and records, and restores the two application tables in one PostgreSQL transaction.

**Important:** The restore replaces all existing rows in the target `expenses` and `budgets` tables. Run it only against the dedicated disposable Neon branch named `restore-test`. Never provide production or staging credentials.

1. In Neon, select the `restore-test` branch and copy its connection string.
2. Ensure the application tables exist on that branch. If needed, open the staging app's deployment process against the restore-test database only, or initialize the schema using the project's database setup.
3. Run `python restore_database.py`.
4. Type `RESTORE-TEST` when asked to confirm the target branch.
5. Paste the `restore-test` connection string at the hidden prompt and press Enter. The characters will not be displayed.
6. Confirm that the script reports `Restore completed and verified`, with after-counts matching the backup's expense and budget counts.
7. Open the application configured to use the restore-test database and confirm restored records are visible.

The restore runs in a transaction. If an insert or verification step fails, the transaction is rolled back.

## 4. Verification and limitations

- The JSON export contains application data for `expenses` and `budgets`.
- The application schema is created by `database.initialize_db()`; the JSON export is not a full PostgreSQL cluster dump and does not include roles, grants, extensions, or other database objects.
- The restore procedure validates the JSON data and verifies restored row counts.
- A successful restore-test proves that the exported application records can be imported into a compatible application schema. It is not a production disaster-recovery certification.
- The current scripts are manually run. Scheduled backups and automated retention are not configured.
- Production recovery must never be tested by deleting or replacing production data.

## 5. Backup file protection

The `.gitignore` file excludes `database_backups/` and local SQLite database files. Keep all database credentials outside Git and protect exported data because it may contain personal expense notes.

## 6. Status

- Local SQLite backup utility: implemented.
- Neon PostgreSQL JSON export: implemented.
- Backup JSON validation: implemented.
- PostgreSQL restore utility with transaction rollback on failure: implemented.
- Dedicated restore-test workflow: documented; execute and capture its successful result before claiming the live recovery test is complete.
- Scheduled backup automation: not configured.
