# Daily Expense Tracker

A web-based application for recording daily expenses, managing a daily budget, and reviewing spending summaries. The project uses Flask for the backend, HTML/CSS/JavaScript for the interface, and supports SQLite for local development and PostgreSQL for hosted deployment.

## Live Application

- Production: https://daily-expense-tracker-task3.onrender.com/
- Staging: https://daily-expense-tracker-staging.onrender.com/

## GitHub Repository

https://github.com/nasreennadaf620-ux/daily-expense-tracker-task3

## Features

- Set and update a daily budget.
- Add expenses with a category, amount, date, and note.
- View recorded expenses and daily spending totals.
- Edit and delete expense records.
- Filter expenses by category and date.
- View budget usage and remaining balance.
- Health-check endpoint for deployment monitoring.
- Database support for local and hosted environments.

## Technology Stack

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python, Flask
- **Local database:** SQLite
- **Hosted database:** PostgreSQL (Neon)
- **Web server:** Gunicorn
- **Hosting:** Render
- **Version control:** Git and GitHub
- **Automation:** GitHub Actions

## Project Structure

```text
DailyExpenseTracker/
│
├── app.py
├── database.py
├── backup_database.py
├── requirements.txt
├── BACKUP.md
├── DEPLOYMENT_AND_ROLLBACK.md
├── ARCHITECTURE.md
├── DB_SCHEMA.md
├── REQUIREMENTS.md
├── TESTING.md
├── PORTFOLIO_NOTES.md
│
├── templates/
│   └── index.html
│
├── static/
│   ├── style.css
│   └── script.js
│
├── tests/
│
└── .github/
    └── workflows/
        ├── python-tests.yml
        └── production-monitor.yml