# Deployment and Rollback Guide

## 1. Deployment Overview

The Daily Expense Tracker is hosted on Render and uses Neon PostgreSQL for persistent hosted database storage.

The project has two deployment environments:

| Environment | GitHub Branch | Hosting |
|---|---|---|
| Staging | `staging` | Render |
| Production | `main` | Render |

Each environment has its own Render service and Neon database branch.

## 2. Application Configuration

Build command:

`pip install -r requirements.txt`

Start command:

`gunicorn app:app`

The hosted services use the `DATABASE_URL` environment variable to connect to their respective Neon PostgreSQL databases.

Database credentials must remain private and must not be committed to GitHub.

Locally, SQLite is used when `DATABASE_URL` is not configured.

## 3. Deployment Workflow

1. Develop and update the application.
2. Commit changes to the `staging` branch.
3. GitHub Actions runs automated Python unit tests.
4. Render deploys the staging branch after the configured checks pass.
5. Test the application in staging.
6. Verify functionality, database operations, and health status.
7. Merge tested changes into `main`.
8. GitHub Actions checks the production-bound changes.
9. Render deploys the production branch.
10. Verify the production application after deployment.

## 4. Continuous Integration

Workflow file: `.github/workflows/python-tests.yml`

The workflow uses Python 3.13, installs project dependencies, and runs:

`python -m unittest discover -s tests -v`

It is configured for pushes and pull requests involving `main` and `staging`.

## 5. Health Monitoring

Workflow file: `.github/workflows/production-monitor.yml`

The workflow checks the health endpoints of production and staging hourly.

- Production: https://daily-expense-tracker-task3.onrender.com/health
- Staging: https://daily-expense-tracker-staging.onrender.com/health

The workflow retries failed checks before reporting failure.

GitHub Actions failure notifications are configured through account notification settings. Actual email delivery has not been independently verified.

The monitoring checks application availability and database connectivity. Detailed CPU and memory monitoring is not configured.

## 6. Staging Verification

The staging environment was tested for:

- Application availability and database connectivity.
- Adding, editing, and deleting expenses.
- Creating and updating budgets.
- Expense summaries and remaining balance.
- Category and date filtering.
- Data persistence after refreshing.
- Basic response performance.

The rollback procedure was also tested in staging.

## 7. Production Verification

After deployment, the production environment was checked for:

- Successful application loading.
- Database connectivity through the health endpoint.
- Adding a test expense.
- Editing and deleting expenses.
- Data persistence after refreshing.

The production application was verified after the PostgreSQL deployment.

## 8. Rollback Procedure

If a deployment introduces a problem, a previous working version can be restored.

### Git-based rollback

1. Identify the commit that introduced the issue.
2. Create a revert commit using:

`git revert <commit-id>`

3. Push the revert to the appropriate branch.
4. Allow the CI checks to run.
5. Verify the restored application.

### Render rollback

The Render dashboard can be used to redeploy a previous successful deployment when available.

The rollback procedure was tested in staging. A production rollback test has not been performed.

## 9. Database and Backup Considerations

The hosted environments use Neon PostgreSQL. Local development uses SQLite.

The `backup_database.py` script supports local SQLite backups and manual PostgreSQL JSON data exports.

The PostgreSQL export contains data records, not a complete database dump. Automated backup scheduling and full restore testing have not been implemented.

See `BACKUP.md` for details.

## 10. Security Considerations

- Database connection strings are stored as hosting environment variables.
- SQL operations use parameterized queries.
- Input validation is implemented.
- Security-related HTTP response headers are configured.
- Separate database branches are used for staging and production.

The application does not currently implement user authentication or authorization. It is an educational project, not a private financial service.

## 11. Deployment Limitations

Further improvements include:

- Detailed infrastructure monitoring.
- Automated scheduled database backups.
- Full database restoration testing.
- Production rollback testing.
- User authentication and authorization.