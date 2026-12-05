# Project Plan

## Project title
Daily Expense Tracker

## Purpose
Create a small web application that lets a user record daily expenses, set a daily spending budget and review the day's spending.

## Scope

Included in this version:
- Set or update one daily budget for the current date.
- Add an expense with category, amount and optional note.
- Display today's total spending, budget and remaining balance.
- Display recent expenses and the complete expense list.
- Search expenses by category and filter them by date.
- Edit and delete saved expenses.
- Store records locally in SQLite.
- Provide responsive styling and input validation.

Not included in this version:
- User accounts, login or cloud synchronization.
- Bank-account integration or automatic transaction imports.
- Multi-currency conversion, recurring expenses or shared household budgets.
- Public hosting or production deployment.

## Development phases

| Phase | Work | Deliverable |
|---|---|---|
| 1. Planning | Define the purpose, users, scope and required features | Project plan and requirements |
| 2. Design | Select the frontend/backend/database structure and data fields | Architecture and database schema |
| 3. Implementation | Build the interface, Flask routes and SQLite operations | Working application |
| 4. Integration | Connect browser requests, backend routes and database operations | End-to-end features |
| 5. Testing | Check valid and invalid inputs, CRUD operations, filters and persistence | Test cases and results |
| 6. Improvement | Correct validation, resource handling, filtering and schema naming | Revised application |
| 7. Documentation | Prepare setup guide, API summary and project report | README and report |
| 8. Review and portfolio | Demonstrate the project, record actual feedback and publish source code | Feedback record and GitHub repository |

## Risks and controls

- **Data loss during changes:** keep a backup of the SQLite database before applying updates; the budget-column migration is non-destructive and is tested against a copy.
- **Invalid values:** validate amounts and text in both JavaScript and Flask.
- **Different working directories:** resolve the database path relative to `app.py`.
- **Unverified results:** distinguish automated checks from manual browser checks and record only tests that were actually performed.
