
"""Flask application for a personal daily expense tracker."""

import math
import sqlite3
from datetime import date, datetime, timedelta

import psycopg
from flask import Flask, jsonify, render_template, request

from database import get_db_connection, initialize_db, using_postgres

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024

initialize_db()


def _sql(query):
    """Use the correct parameter placeholder for the selected database."""
    return query.replace("?", "%s") if using_postgres() else query


def _request_data():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def _positive_finite_number(value):
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    if not math.isfinite(number) or number <= 0:
        return None
    return number


def _validated_expense_fields(data):
    category_value = data.get("category", "")
    note_value = data.get("note", "")

    if not isinstance(category_value, str):
        return None, ("Category is required and must be text.", 400)

    category = category_value.strip()
    if not category:
        return None, ("Category is required.", 400)
    if len(category) > 80:
        return None, ("Category must be 80 characters or fewer.", 400)

    amount = _positive_finite_number(data.get("amount"))
    if amount is None:
        return None, ("Enter a valid positive amount.", 400)

    if note_value is None:
        note = ""
    elif isinstance(note_value, str):
        note = note_value.strip()
    else:
        return None, ("Note must be text.", 400)

    if len(note) > 300:
        return None, ("Note must be 300 characters or fewer.", 400)

    return {"category": category, "amount": amount, "note": note}, None


def _is_database_error(error):
    return isinstance(error, (sqlite3.Error, psycopg.Error))


def _database_error(action):
    app.logger.exception("Database error while attempting to %s", action)
    return jsonify({
        "success": False,
        "message": "A database error occurred. Please try again."
    }), 500


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/set_budget", methods=["POST"])
def set_budget():
    budget = _positive_finite_number(_request_data().get("budget"))
    if budget is None:
        return jsonify({
            "success": False,
            "message": "Please enter a valid positive budget."
        }), 400

    try:
        with get_db_connection() as connection:
            connection.execute(
                _sql("""
                    INSERT INTO budgets (budget_date, amount)
                    VALUES (?, ?)
                    ON CONFLICT(budget_date)
                    DO UPDATE SET amount = excluded.amount
                """),
                (date.today().isoformat(), budget),
            )
    except (sqlite3.Error, psycopg.Error):
        return _database_error("save the daily budget")

    return jsonify({
        "success": True,
        "message": "Daily budget saved successfully."
    })


@app.route("/add_expense", methods=["POST"])
def add_expense():
    fields, error = _validated_expense_fields(_request_data())
    if error:
        message, status = error
        return jsonify({"success": False, "message": message}), status

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        with get_db_connection() as connection:
            connection.execute(
                _sql("""
                    INSERT INTO expenses (category, amount, note, date)
                    VALUES (?, ?, ?, ?)
                """),
                (fields["category"], fields["amount"], fields["note"], created_at),
            )
    except (sqlite3.Error, psycopg.Error):
        return _database_error("add an expense")

    return jsonify({
        "success": True,
        "message": "Expense added successfully."
    }), 201


@app.route("/summary", methods=["GET"])
def summary():
    today = date.today()
    today_text = today.isoformat()
    start_of_day = today_text + " 00:00:00"
    start_of_next_day = (today + timedelta(days=1)).isoformat() + " 00:00:00"

    try:
        with get_db_connection() as connection:
            budget_row = connection.execute(
                _sql("SELECT amount FROM budgets WHERE budget_date = ?"),
                (today_text,),
            ).fetchone()

            total_row = connection.execute(
                _sql("""
                    SELECT COALESCE(SUM(amount), 0) AS total
                    FROM expenses
                    WHERE date >= ? AND date < ?
                """),
                (start_of_day, start_of_next_day),
            ).fetchone()

            recent_expenses = connection.execute(
                _sql("""
                    SELECT id, category, amount, note, date
                    FROM expenses
                    WHERE date >= ? AND date < ?
                    ORDER BY date DESC, id DESC
                    LIMIT 10
                """),
                (start_of_day, start_of_next_day),
            ).fetchall()
    except (sqlite3.Error, psycopg.Error):
        return _database_error("load the daily summary")

    daily_budget = float(budget_row["amount"]) if budget_row else 0.0
    total_spent = float(total_row["total"])

    return jsonify({
        "date": today_text,
        "total_spent": total_spent,
        "daily_budget": daily_budget,
        "remaining": daily_budget - total_spent,
        "expenses": [dict(expense) for expense in recent_expenses],
    })


@app.route("/all_expenses", methods=["GET"])
def all_expenses():
    category = request.args.get("category", "").strip()
    expense_date = request.args.get("date", "").strip()

    if len(category) > 80:
        return jsonify({
            "success": False,
            "message": "Search category must be 80 characters or fewer."
        }), 400

    if expense_date:
        try:
            parsed_date = date.fromisoformat(expense_date)
            if parsed_date.isoformat() != expense_date:
                raise ValueError
        except ValueError:
            return jsonify({
                "success": False,
                "message": "Please provide a valid date in YYYY-MM-DD format."
            }), 400

    conditions = []
    parameters = []

    if category:
        escaped_category = (
            category.replace("\\", "\\\\")
            .replace("%", "\\%")
            .replace("_", "\\_")
        )
        if using_postgres():
            conditions.append("category ILIKE ? ESCAPE '\\'")
        else:
            conditions.append("category LIKE ? ESCAPE '\\' COLLATE NOCASE")
        parameters.append(f"%{escaped_category}%")

    if expense_date:
        day_start = parsed_date.isoformat() + " 00:00:00"
        next_day_start = (parsed_date + timedelta(days=1)).isoformat() + " 00:00:00"
        conditions.append("date >= ? AND date < ?")
        parameters.extend((day_start, next_day_start))

    query = "SELECT id, category, amount, note, date FROM expenses"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY date DESC, id DESC"

    try:
        with get_db_connection() as connection:
            expenses = connection.execute(_sql(query), parameters).fetchall()
    except (sqlite3.Error, psycopg.Error):
        return _database_error("load expenses")

    return jsonify({
        "success": True,
        "expenses": [dict(expense) for expense in expenses]
    })


@app.route("/edit_expense/<int:expense_id>", methods=["PUT"])
def edit_expense(expense_id):
    fields, error = _validated_expense_fields(_request_data())
    if error:
        message, status = error
        return jsonify({"success": False, "message": message}), status

    try:
        with get_db_connection() as connection:
            cursor = connection.execute(
                _sql("""
                    UPDATE expenses
                    SET category = ?, amount = ?, note = ?
                    WHERE id = ?
                """),
                (fields["category"], fields["amount"], fields["note"], expense_id),
            )
            updated = cursor.rowcount
    except (sqlite3.Error, psycopg.Error):
        return _database_error("update an expense")

    if updated == 0:
        return jsonify({
            "success": False,
            "message": "Expense not found."
        }), 404

    return jsonify({
        "success": True,
        "message": "Expense updated successfully."
    })


@app.route("/delete_expense/<int:expense_id>", methods=["DELETE"])
def delete_expense(expense_id):
    try:
        with get_db_connection() as connection:
            cursor = connection.execute(
                _sql("DELETE FROM expenses WHERE id = ?"),
                (expense_id,),
            )
            deleted = cursor.rowcount
    except (sqlite3.Error, psycopg.Error):
        return _database_error("delete an expense")

    if deleted == 0:
        return jsonify({
            "success": False,
            "message": "Expense not found."
        }), 404

    return jsonify({
        "success": True,
        "message": "Expense deleted successfully."
    })


@app.route("/health", methods=["GET"])
def health_check():
    try:
        with get_db_connection() as connection:
            connection.execute("SELECT 1").fetchone()
        return jsonify({
            "status": "healthy",
            "database": "connected"
        }), 200
    except (sqlite3.Error, psycopg.Error):
        return jsonify({
            "status": "unhealthy",
            "database": "disconnected"
        }), 503


@app.after_request
def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


if __name__ == "__main__":
    app.run(debug=False)
