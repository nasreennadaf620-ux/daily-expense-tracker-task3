# Daily Expense Tracker – Portfolio Notes

## Project Overview

The Daily Expense Tracker is a web application developed to record daily expenses, manage budgets, and understand spending patterns.

It demonstrates the use of frontend development, Python backend programming, database management, testing, and cloud deployment.

## Technology Stack

- Python
- Flask
- HTML, CSS, JavaScript
- SQLite for local development
- PostgreSQL using Neon for hosted environments
- Gunicorn
- Render
- Git and GitHub
- GitHub Actions

## Main Features

- Set and update daily budgets.
- Add, edit, and delete expenses.
- Organize expenses by category.
- Filter records by category and date.
- View total spending and remaining budget.
- Store data in a database.
- Check application and database health.

## Deployment

**Production application:**  
https://daily-expense-tracker-task3.onrender.com/

**Staging application:**  
https://daily-expense-tracker-staging.onrender.com/

**Source code:**  
https://github.com/nasreennadaf620-ux/daily-expense-tracker-task3

The production and staging environments are hosted separately on Render and use separate Neon PostgreSQL database branches.

## Testing

The project includes 10 local automated unit tests. Staging and production were also checked for important expense and budget operations.

Basic performance checks and a staging rollback test were performed.

## Learning Outcomes

Through this project, the following areas were practised:

- Building a web application with Flask.
- Connecting an application to SQLite and PostgreSQL.
- Performing database operations.
- Testing application functionality.
- Deploying an application to a hosting platform.
- Using GitHub Actions for automated testing and health checks.
- Understanding staging, production, backups, and rollback procedures.

## Current Limitations

- User authentication and authorization are not implemented.
- Automated backup scheduling is not configured.
- Full database restoration has not been tested.
- Production rollback has not been tested.
- Detailed infrastructure monitoring is limited.

This project is intended for educational and portfolio purposes.