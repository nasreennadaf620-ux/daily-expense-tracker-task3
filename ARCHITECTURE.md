# Application Architecture

![Daily Expense Tracker architecture](architecture_diagram.png)

## Main components

1. **Browser frontend:** `templates/index.html` provides page structure, `static/style.css` controls the layout, and `static/script.js` handles interactions and Fetch API requests.
2. **Flask backend:** `app.py` receives HTTP requests, validates submitted values, applies application rules and returns JSON responses.
3. **Database helper:** `database.py` manages SQLite connections and transactions, initializes tables, and safely renames the legacy budget date column.
4. **SQLite database:** `expense_tracker.db` stores rows in the `expenses` and `budgets` tables.

## Request flow

1. The user enters a budget or expense in the browser.
2. JavaScript sends a request to a Flask route using the Fetch API.
3. Flask validates the submitted data on the server.
4. The database helper executes parameterized SQL using a managed connection.
5. Flask returns JSON and JavaScript updates the page.

The `expenses` and `budgets` tables are independent. This is a local, single-user project; it does not implement accounts or cloud synchronization.
