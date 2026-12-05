# Database Schema

## expenses

| Column | Type | Purpose |
|---|---|---|
| id | INTEGER PRIMARY KEY AUTOINCREMENT | Unique expense identifier |
| category | TEXT NOT NULL | Expense category |
| amount | REAL NOT NULL CHECK(amount > 0) | Positive expense amount |
| note | TEXT | Optional note |
| date | TEXT NOT NULL | Local date and time in `YYYY-MM-DD HH:MM:SS` format |

## budgets

| Column | Type | Purpose |
|---|---|---|
| id | INTEGER PRIMARY KEY AUTOINCREMENT | Unique budget identifier |
| budget_date | TEXT NOT NULL UNIQUE | Date for the daily budget, in `YYYY-MM-DD` format |
| amount | REAL NOT NULL CHECK(amount > 0) | Positive daily budget amount |

The application creates indexes for expense date/time and category lookups. Existing project databases that use the legacy `budgets.month` column are migrated to `budgets.budget_date` by SQLite's column-rename operation, keeping the original rows.
