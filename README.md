# Daily Expense Tracker

A beginner-friendly web application for recording daily expenses and comparing spending with a daily budget. The project uses HTML, CSS and JavaScript for the interface, Python with Flask for the backend, and SQLite for permanent local storage.

## Features

- Set or update a daily budget.
- Add expenses with a category, amount and optional note.
- View today's spending, daily budget and remaining amount.
- View the ten most recent expenses for today.
- View all saved expenses.
- Search expenses by category and filter them by date.
- Edit and delete saved expenses.
- Store expense and budget records in an SQLite database.
- Validate user input in both the browser and backend.
- Responsive layout for smaller screens.

## Technology used

- Frontend: HTML5, CSS3 and JavaScript
- Backend: Python and Flask
- Database: SQLite
- Tools: Visual Studio Code and a web browser

## Project structure

```text
DailyExpenseTracker/
├── app.py
├── database.py
├── requirements.txt
├── README.md
├── .gitignore
├── expense_tracker.db       # created automatically; excluded from Git
├── templates/
│   └── index.html
├── static/
│   ├── script.js
│   └── style.css
└── tests/
    └── test_app.py
```

## Setup and run

1. Install Python 3.10 or later.
2. Open a terminal in the project folder.
3. (Recommended) Create and activate a virtual environment.
4. Install the dependency:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Start the application:

   ```bash
   python app.py
   ```

6. Open `http://127.0.0.1:5000` in a browser.

The database file is created automatically next to `app.py` the first time the application starts. Keep the database file locally to retain your records. It is excluded from Git because it contains locally entered expense data.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Display the application |
| POST | `/set_budget` | Save or update today's budget |
| POST | `/add_expense` | Add a new expense |
| GET | `/summary` | Retrieve today's summary and recent expenses |
| GET | `/all_expenses` | Retrieve expenses; optional `category` and `date` query filters |
| PUT | `/edit_expense/<id>` | Update an expense |
| DELETE | `/delete_expense/<id>` | Delete an expense |

## Database design

The `expenses` table stores each expense with an automatically generated ID, category, amount, optional note and date/time. The `budgets` table stores one budget amount for each date. Existing databases created by the earlier project version are migrated by renaming the old `month` column to `budget_date`; existing budget rows are retained.

## Testing

Automated backend tests are provided in `tests/test_app.py`. Run them with:

```bash
python -m unittest discover -s tests -v
```

Also complete the manual browser checks in `TESTING.md` before submitting. Automated tests do not replace testing the application on the target laptop/browser.

## Licensing and attribution

The project files are original project-specific code prepared for this learning project. Flask is a third-party dependency and is distributed under its own BSD-style license. No third-party images, icons or copied website templates are required by this project. Follow your institution's rules for disclosing AI assistance when submitting coursework.


## Architecture and evidence

See `architecture_diagram.png` and the `screenshots/` folder for the architecture and captured project evidence. The database file is intentionally excluded from this source package; it is created automatically when the app first runs. Do not publish personal expense records.
Staging deployment pipeline verification.
