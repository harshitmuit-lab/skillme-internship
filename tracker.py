"""Domain models for the CLI expense tracker."""


class Expense:
    """Represents a single expense record."""

    def __init__(self, date, category, description, amount):
        self.date = date.strip()
        self.category = category.strip()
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
    """Holds Expense objects and provides summary and search operations."""

    def __init__(self, expenses=None):
        self.expenses = list(expenses) if expenses is not None else []

    def add_expense(self, expense):
        """Add an Expense object to the tracker."""
        self.expenses.append(expense)

    def total_spent(self):
        """Return the sum of all expense amounts."""
        return sum(expense.amount for expense in self.expenses)

    def _group_totals(self, key_fn):
        """Sum expense amounts grouped by the key returned from key_fn."""
        totals = {}
        for expense in self.expenses:
            key = key_fn(expense)
            totals[key] = totals.get(key, 0.0) + expense.amount
        return totals

    def totals_by_category(self):
        """Return a dictionary mapping each category to its total amount."""
        return self._group_totals(lambda expense: expense.category)

    def totals_by_month(self):
        """Return a dictionary mapping each YYYY-MM month to its total amount."""
        return self._group_totals(lambda expense: expense.date[:7])

    def biggest_expense(self):
        """Return the single Expense with the largest amount, or None."""
        if not self.expenses:
            return None
        return max(self.expenses, key=lambda expense: expense.amount)

    def search(self, keyword):
        """Return expenses whose description contains keyword (case-insensitive)."""
        query = keyword.strip().lower()
        if not query:
            return []
        return [
            expense
            for expense in self.expenses
            if query in expense.description.lower()
        ]
