"""CSV and JSON file storage helpers for the expense tracker."""

import csv
import json
from pathlib import Path

from tracker import Expense

CSV_FIELDNAMES = ["date", "category", "description", "amount"]


def load_expenses(path):
    """Read expenses from a CSV file, fixing whitespace and skipping bad rows.

    Returns a tuple of (expenses, skipped_count).
    """
    expenses = []
    skipped = 0

    with open(path, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            date = (row.get("date") or "").strip()
            category = (row.get("category") or "").strip()
            description = (row.get("description") or "").strip()
            raw_amount = (row.get("amount") or "").strip()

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


def append_expense(path, expense):
    """Append a single Expense row to the CSV file, creating headers if needed."""
    file_path = Path(path)
    needs_header = not file_path.exists() or file_path.stat().st_size == 0
    needs_newline = False

    if not needs_header:
        with open(file_path, mode="rb") as check_file:
            check_file.seek(-1, 2)
            needs_newline = check_file.read(1) not in (b"\n", b"\r")

    with open(file_path, mode="a", newline="", encoding="utf-8") as file:
        if needs_newline:
            file.write("\n")
        writer = csv.DictWriter(file, fieldnames=CSV_FIELDNAMES)
        if needs_header:
            writer.writeheader()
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
