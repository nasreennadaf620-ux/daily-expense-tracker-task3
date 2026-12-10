# Testing and Verification Report

## 1. Overview

Testing was performed to check application functionality, database operations, deployment, and basic performance.

## 2. Automated Unit Testing

The project uses Python's `unittest` framework.

Command:

`python -m unittest discover -s tests -v`

**Result: All 10 local unit tests passed.**

The tests cover:

1. Adding expenses and checking summary totals.
2. Filtering expenses by category and date.
3. Editing and deleting expenses.
4. Checking the health endpoint.
5. Loading the home page.
6. Rejecting invalid budgets.
7. Rejecting invalid expense data.
8. Renaming an older budget column without losing rows.
9. Checking security response headers.
10. Setting a budget and reading the summary.

These tests were run locally using SQLite. They were not all run as automated integration tests against hosted PostgreSQL.

## 3. Staging Environment Testing

The staging application was tested using its hosted PostgreSQL database.

The following operations were verified:

- Application and database health.
- Adding, editing, and deleting expenses.
- Creating and updating budgets.
- Viewing expense summaries.
- Checking the remaining budget.
- Filtering by category and date.
- Confirming data persistence after refreshing.

**Result:** The tested operations worked in staging.

## 4. Production Environment Testing

After deployment, the production application was checked.

The following were verified:

- Application loaded successfully.
- Health endpoint reported a connected database.
- A test expense could be added.
- The expense could be edited and deleted.
- Data remained available after refreshing.

**Result:** The described production checks were successful.

## 5. Performance Checks

Basic response checks were performed against staging.

### Homepage Requests

- Total requests: 15
- Successful requests: 15
- Failed requests: 0
- Average response time: approximately 449.87 ms
- Fastest response: approximately 300.48 ms
- Slowest response: approximately 936.32 ms

### Concurrent Health Requests

- Total requests: 15
- Successful requests: 15
- Failed requests: 0
- Average response time: approximately 686.94 ms
- Fastest response: approximately 406.94 ms
- Slowest response: approximately 1129.18 ms

These were basic checks, not a formal large-scale load or stress test.

## 6. Deployment and Monitoring Checks

GitHub Actions runs unit tests on configured branch updates and pull requests.

A separate scheduled workflow checks the health endpoints of staging and production.

The deployed health endpoints were checked, and the production database connection was confirmed.

Detailed CPU and memory monitoring is not configured.

## 7. Rollback Testing

The rollback procedure was tested in staging.

A previous staging version was restored successfully.

A production rollback test has not been performed.

## 8. Backup Testing

The backup script was tested with the staging PostgreSQL database.

A JSON export containing expense and budget records was created and checked.

This export is a data backup, not a complete database dump. Automated backup scheduling and full restoration testing have not been implemented.

## 9. Testing Limitations

The following limitations remain:

- Automated unit tests primarily use SQLite.
- A complete automated PostgreSQL integration test suite is not configured.
- Performance testing was limited to basic requests.
- Production rollback has not been tested.
- Full backup restoration has not been tested.
- Detailed infrastructure monitoring is limited.

## 10. Conclusion

The application passed the local unit tests and the described staging and production functional checks. Deployment and basic monitoring workflows are operational.

Further work is required for comprehensive PostgreSQL integration testing, automated backups, restoration testing, production rollback verification, and detailed infrastructure monitoring.