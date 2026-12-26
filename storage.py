"""CSV and JSON file storage helpers for the expense tracker."""

import csv
import json
from pathlib import Path

from tracker import Expense

CSV_FIELDNAMES = ["date", "category", "description", "amount"]


def load_expenses(path):
    """Read expenses from a CSV file, fixing whitespace and skipping bad rows.

    Raises FileNotFoundError if the file does not exist, or ValueError if
    required CSV columns are missing. Returns (expenses, skipped_count).
    """
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")

    expenses = []
    skipped = 0

    with open(file_path, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames:
            raise ValueError(f"CSV file is empty or missing headers: {path}")

        normalized_fields = {name.strip().lower() for name in reader.fieldnames if name}
        missing = [col for col in CSV_FIELDNAMES if col not in normalized_fields]
        if missing:
            raise ValueError(
                f"CSV file is missing required column(s): {', '.join(missing)}"
            )

        for row in reader:
            cleaned = {
                (key.strip().lower() if key else ""): (value or "").strip()
                for key, value in row.items()
            }
            date = cleaned.get("date", "")
            category = cleaned.get("category", "")
            description = cleaned.get("description", "")
            raw_amount = cleaned.get("amount", "")

            if not date or not category or not description or not raw_amount:
                skipped += 1
                continue

            try:
                amount = float(raw_amount)
            except ValueError:
                skipped += 1
                continue

            if amount <= 0:
                skipped += 1
                continue

            expenses.append(Expense(date, category, description, amount))

    return expenses, skipped


def export_csv(path, expenses):
    """Write a list of Expense objects out to a CSV file."""
    with open(path, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_FIELDNAMES)
        writer.writeheader()
        for expense in expenses:
            writer.writerow(expense.to_dict())


def export_report(path, category_totals):
    """Write category totals to a JSON report file."""
    rounded = {
        category: round(total, 2)
        for category, total in sorted(
            category_totals.items(), key=lambda item: item[1], reverse=True
        )
    }
    with open(path, mode="w", encoding="utf-8") as file:
        json.dump(rounded, file, indent=2)
