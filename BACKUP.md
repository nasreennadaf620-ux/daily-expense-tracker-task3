
# Database Backup Strategy

## 1. Local SQLite Backup

The project includes `backup_database.py` to create a local copy of the SQLite database.

Run:

```bash
python backup_database.py
```

Choose option 1 to create a timestamped SQLite backup inside the `database_backups` folder.

## 2. Neon PostgreSQL Backup

The backup script also supports exporting data from the Neon PostgreSQL database.

Choose option 2 and provide the database connection string when prompted.

The script exports the following tables into a timestamped JSON file:

- Expenses
- Daily budgets

The exported file is stored in the `database_backups` folder.

## 3. Backup Verification

The PostgreSQL export was tested using the staging database.

The generated JSON file was checked and contained expense records and budget records.

## 4. Backup File Protection

The `.gitignore` file excludes the `database_backups` folder and SQLite database files.

Database connection strings must be kept private and must not be committed to GitHub.

## 5. Production Environment

The application uses Neon PostgreSQL for persistent database storage.

The PostgreSQL backup script currently performs a manual JSON data export. It does not provide automatic scheduled backups or a complete database restoration procedure.

## 6. Current Status

- Local SQLite backup: Implemented and tested.
- Neon PostgreSQL JSON export: Implemented and tested on staging.
- Backup file contents: Verified.
- Backup folder exclusion from Git: Configured.
- Automatic scheduled backups: Not configured.
- Complete database restoration: Not yet implemented.
- Production backup recovery: Not yet tested.

