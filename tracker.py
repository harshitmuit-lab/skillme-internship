"""Domain models for the CLI expense tracker."""


class Expense:
    """Represents a single expense record."""

    def __init__(self, date, category, description, amount, expense_id=None):
        self.id = expense_id
        self.date = date.strip()
        self.category = category.strip().title()
        self.description = description.strip()
        self.amount = float(amount)

    def to_dict(self):
        """Return a dictionary representation matching the CSV columns."""
        return {
            "date": self.date,
            "category": self.category,
            "description": self.description,
            "amount": f"{self.amount:.2f}",
        }

    def __str__(self):
        """Return a neatly aligned single-line string for terminal output."""
        return (
            f"{self.date:<12} "
            f"{self.category:<15} "
            f"{self.description:<30} "
            f"{self.amount:>8.2f}"
        )


class ExpenseTracker:
    """Reads and writes Expense records using a SQLite database."""

    def __init__(self, db_path=None):
        import db

        self._db = db
        self.db_path = db.DEFAULT_DB_PATH if db_path is None else db_path
        self._db.init_db(self.db_path)

    def add_expense(self, expense):
        """Persist an Expense object to SQLite and return its assigned ID."""
        expense_id = self._db.add_expense(expense, self.db_path)
        expense.id = expense_id
        return expense_id

    def get_all(self, month=None):
        """Return all stored Expense objects, optionally filtered by YYYY-MM."""
        return self._db.get_all(self.db_path, month=month)

    def total_spent(self, month=None):
        """Return the sum of all expense amounts, optionally for one month."""
        return sum(expense.amount for expense in self.get_all(month=month))

    def totals_by_category(self, month=None):
        """Return {category: total} from SQL GROUP BY category."""
        return self._db.totals_by_category(self.db_path, month=month)

    def totals_by_month(self):
        """Return {YYYY-MM: total} from SQL GROUP BY month."""
        return self._db.totals_by_month(self.db_path)

    def biggest_expense(self, month=None):
        """Return the single largest Expense, optionally filtered by YYYY-MM."""
        return self._db.biggest_expense(self.db_path, month=month)

    def search(self, keyword):
        """Return expenses whose description contains keyword (case-insensitive)."""
        return self._db.search_expenses(keyword, self.db_path)

    def delete_expense(self, expense_id):
        """Delete an expense by ID and return True if it existed."""
        return self._db.delete_expense(expense_id, self.db_path)

    def import_csv(self, csv_path):
        """Import expenses from a CSV file into SQLite."""
        return self._db.import_csv(csv_path, self.db_path)
