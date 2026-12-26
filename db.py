"""SQLite database layer for the CLI expense tracker."""

import sqlite3
from pathlib import Path

from storage import load_expenses
from tracker import Expense

DEFAULT_DB_PATH = Path(__file__).parent / "expenses.db"


def get_connection(db_path=DEFAULT_DB_PATH):
    """Connect to the SQLite database and ensure the expenses table exists."""
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            amount REAL NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def init_db(db_path=DEFAULT_DB_PATH):
    """Initialize the database file and expenses table if missing."""
    conn = get_connection(db_path)
    conn.close()


def _row_to_expense(row):
    """Convert a sqlite3.Row object into an Expense instance."""
    return Expense(
        date=row["date"],
        category=row["category"],
        description=row["description"],
        amount=row["amount"],
        expense_id=row["id"],
    )


def add_expense(expense, db_path=DEFAULT_DB_PATH):
    """Insert a single Expense into the database and return its new row ID."""
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO expenses (date, category, description, amount)
            VALUES (?, ?, ?, ?)
            """,
            (expense.date, expense.category, expense.description, expense.amount),
        )
        conn.commit()
        return cursor.lastrowid


def get_all(db_path=DEFAULT_DB_PATH, month=None):
    """Return all expenses ordered by date, optionally filtered by YYYY-MM."""
    with get_connection(db_path) as conn:
        if month:
            cursor = conn.execute(
                """
                SELECT id, date, category, description, amount
                FROM expenses
                WHERE date LIKE ?
                ORDER BY date, id
                """,
                (f"{month}%",),
            )
        else:
            cursor = conn.execute(
                """
                SELECT id, date, category, description, amount
                FROM expenses
                ORDER BY date, id
                """
            )
        return [_row_to_expense(row) for row in cursor.fetchall()]


def totals_by_category(db_path=DEFAULT_DB_PATH, month=None):
    """Return {category: total} computed with SQL GROUP BY category."""
    with get_connection(db_path) as conn:
        if month:
            cursor = conn.execute(
                """
                SELECT category, SUM(amount) AS total
                FROM expenses
                WHERE date LIKE ?
                GROUP BY category
                ORDER BY total DESC
                """,
                (f"{month}%",),
            )
        else:
            cursor = conn.execute(
                """
                SELECT category, SUM(amount) AS total
                FROM expenses
                GROUP BY category
                ORDER BY total DESC
                """
            )
        return {row["category"]: float(row["total"]) for row in cursor.fetchall()}


def totals_by_month(db_path=DEFAULT_DB_PATH):
    """Return {YYYY-MM: total} computed with SQL GROUP BY month."""
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            SELECT substr(date, 1, 7) AS month, SUM(amount) AS total
            FROM expenses
            GROUP BY month
            ORDER BY month
            """
        )
        return {row["month"]: float(row["total"]) for row in cursor.fetchall()}


def biggest_expense(db_path=DEFAULT_DB_PATH, month=None):
    """Return the single largest Expense, optionally filtered by YYYY-MM."""
    with get_connection(db_path) as conn:
        if month:
            cursor = conn.execute(
                """
                SELECT id, date, category, description, amount
                FROM expenses
                WHERE date LIKE ?
                ORDER BY amount DESC, id ASC
                LIMIT 1
                """,
                (f"{month}%",),
            )
        else:
            cursor = conn.execute(
                """
                SELECT id, date, category, description, amount
                FROM expenses
                ORDER BY amount DESC, id ASC
                LIMIT 1
                """
            )
        row = cursor.fetchone()
        return _row_to_expense(row) if row else None


def search_expenses(keyword, db_path=DEFAULT_DB_PATH):
    """Return expenses whose description matches keyword (case-insensitive)."""
    query = keyword.strip().lower()
    if not query:
        return []
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            SELECT id, date, category, description, amount
            FROM expenses
            WHERE LOWER(description) LIKE ?
            ORDER BY date, id
            """,
            (f"%{query}%",),
        )
        return [_row_to_expense(row) for row in cursor.fetchall()]


def delete_expense(expense_id, db_path=DEFAULT_DB_PATH):
    """Delete an expense by ID and return True if a row was deleted."""
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            "DELETE FROM expenses WHERE id = ?",
            (expense_id,),
        )
        conn.commit()
        return cursor.rowcount > 0


def import_csv(csv_path, db_path=DEFAULT_DB_PATH):
    """Load expenses from a CSV file into SQLite, skipping duplicates.

    Reuses the Week 2 CSV cleaning logic in storage.load_expenses().
    Returns a tuple of (imported_count, duplicate_count, invalid_count).
    """
    expenses, invalid_count = load_expenses(csv_path)
    imported_count = 0
    duplicate_count = 0

    with get_connection(db_path) as conn:
        for expense in expenses:
            existing = conn.execute(
                """
                SELECT 1
                FROM expenses
                WHERE date = ? AND category = ? AND description = ? AND amount = ?
                LIMIT 1
                """,
                (expense.date, expense.category, expense.description, expense.amount),
            ).fetchone()

            if existing:
                duplicate_count += 1
                continue

            conn.execute(
                """
                INSERT INTO expenses (date, category, description, amount)
                VALUES (?, ?, ?, ?)
                """,
                (expense.date, expense.category, expense.description, expense.amount),
            )
            imported_count += 1

        conn.commit()

    return imported_count, duplicate_count, invalid_count
