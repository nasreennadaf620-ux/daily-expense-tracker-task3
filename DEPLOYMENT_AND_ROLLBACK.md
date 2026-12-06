# Deployment, Rollback and Recovery

## Deployment Process

The application uses separate staging and production environments on Render.

1. Changes are pushed to the staging branch.
2. GitHub Actions runs automated Python tests.
3. The application is checked in the staging environment.
4. A pull request is created from staging to main.
5. After the required checks pass, the pull request is merged.
6. Render automatically deploys the updated main branch after CI checks pass.
7. The production application and its health endpoint are checked after deployment.

## Rollback Procedure

If a deployment introduces an issue:

1. Check GitHub Actions results and Render deployment events and logs.
2. Identify the commit that introduced the problem.
3. Use Git to create a revert commit for that change.
4. Push the revert to the staging branch.
5. Test the reverted application in staging.
6. Create a pull request from staging to main.
7. Merge only after the required checks pass.
8. Verify that Render deploys the reverted version to production.
9. Test the production application and health endpoint.

A Git revert creates a new commit that reverses an earlier change without deleting the project history.

## Database Backup and Recovery Limitations

The project includes a local SQLite backup script named `backup_database.py`.

The script creates timestamped copies of the local database in the `database_backups` folder.

The production application currently uses Render's Free Web Service filesystem, which is temporary. Production database files may be lost during restarts, redeployments or spin-down.

The local backup script does not automatically back up the production database. Automatic production backups and a tested production database recovery procedure are not configured.

## Current Verification Status

- Git-based rollback procedure: Tested on staging.
- Production rollback: Not tested.
- Production health checks: Automated through GitHub Actions.
- Local SQLite backup script: Implemented and tested.
- Automatic production database backups: Not configured.
- Production database recovery: Requires persistent database storage and a backup solution.