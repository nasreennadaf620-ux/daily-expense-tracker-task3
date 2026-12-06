
# Database Backup Strategy

## Local SQLite Backup

The project includes a Python script named `backup_database.py` to create a copy of the local SQLite database.

Run the script using:

```bash
python backup_database.py
```

The script creates a timestamped backup inside the `database_backups` folder.

## Backup Protection

The `.gitignore` file excludes the database backup folder and SQLite database files. This prevents local database files and backups from being accidentally uploaded to GitHub.

## Production Environment Limitation

The application is deployed on Render's Free Web Service plan. Its filesystem is temporary, so SQLite data stored on the service may be lost when the service restarts, redeploys, or spins down.

The local backup script does not automatically back up the production database.

## Future Improvement

For reliable production data protection, the application should use a persistent database service with a scheduled backup process and tested recovery procedure.

## Current Status

- Local SQLite backup script: Implemented and tested.
- Backup folder exclusion from Git: Verified.
- Automatic production database backups: Not configured.
- Production data recovery: Requires a persistent database and backup solution.

