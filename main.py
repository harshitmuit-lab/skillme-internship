"""Command-line interface and interactive menu for the SQLite expense tracker."""

import argparse
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

from storage import export_csv, export_report
from tracker import Expense, ExpenseTracker

BASE_DIR = Path(__file__).parent
DEFAULT_CSV_PATH = BASE_DIR / "data" / "expenses.csv"
DEFAULT_REPORT_PATH = BASE_DIR / "report.json"
DEFAULT_EXPORT_CSV_PATH = BASE_DIR / "expenses_export.csv"


def validate_date(value):
    """Validate and return a YYYY-MM-DD date string."""
    cleaned = value.strip()
    try:
        datetime.strptime(cleaned, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError(
            f"Invalid date '{cleaned}'. Use YYYY-MM-DD (e.g., 2026-12-26)."
        ) from exc
    return cleaned


def validate_month(value):
    """Validate and return a YYYY-MM month string."""
    cleaned = value.strip()
    try:
        datetime.strptime(cleaned, "%Y-%m")
    except ValueError as exc:
        raise ValueError(
            f"Invalid month '{cleaned}'. Use YYYY-MM (e.g., 2026-12)."
        ) from exc
    return cleaned


def validate_amount(raw_value):
    """Validate and return a positive float amount."""
    try:
        amount = float(str(raw_value).strip())
    except ValueError as exc:
        raise ValueError(
            f"Invalid amount '{raw_value}'. Please enter a positive number (e.g., 12.50)."
        ) from exc
    if amount <= 0:
        raise ValueError(f"Invalid amount '{raw_value}'. Amount must be greater than zero.")
    return amount


def print_expenses(expenses, title=None):
    """Print expenses in aligned columns including their database ID."""
    if not expenses:
        print("No expenses found.")
        return

    if title:
        print(f"\n{title}")
    print(f"\n{'ID':>4}  {'Date':<12} {'Category':<15} {'Description':<30} {'Amount':>8}")
    print("-" * 74)
    total = 0.0
    for expense in expenses:
        row_id = expense.id if expense.id is not None else "-"
        print(f"{row_id:>4}  {expense}")
        total += expense.amount
    print("-" * 74)
    print(f"{'Total':<65} {total:>8.2f}")


def print_grouped_totals(totals, heading, sort_by_value=False):
    """Print grouped totals in neat aligned columns with a grand total."""
    if not totals:
        print("No expenses found.")
        return

    if sort_by_value:
        items = sorted(totals.items(), key=lambda item: item[1], reverse=True)
    else:
        items = sorted(totals.items())

    print(f"\n{heading:<15} {'Total':>10}")
    print("-" * 26)
    grand_total = 0.0
    for label, amount in items:
        print(f"{label:<15} {amount:>10.2f}")
        grand_total += amount
    print("-" * 26)
    print(f"{'Total':<15} {grand_total:>10.2f}")


def print_biggest_expense(expense):
    """Print the single largest Expense entry."""
    if expense is None:
        print("No expenses found.")
        return

    print("\nBiggest Expense")
    print("-" * 40)
    if expense.id is not None:
        print(f"{'ID':<12}: {expense.id}")
    print(f"{'Date':<12}: {expense.date}")
    print(f"{'Category':<12}: {expense.category}")
    print(f"{'Description':<12}: {expense.description}")
    print(f"{'Amount':<12}: {expense.amount:.2f}")


def prompt_non_empty(label):
    """Prompt until the user enters a non-empty string."""
    while True:
        value = input(f"{label}: ").strip()
        if value:
            return value
        print(f"{label} cannot be empty. Please try again.")


def prompt_validated(label, validator):
    """Prompt until validator succeeds without raising ValueError."""
    while True:
        raw = input(f"{label}: ").strip()
        try:
            return validator(raw)
        except ValueError as exc:
            print(exc)


def cmd_import(tracker, args):
    """Import expenses from a CSV file into the SQLite database."""
    imported, duplicates, invalid = tracker.import_csv(args.path)
    print(
        f"Import complete from {args.path}: "
        f"{imported} added, {duplicates} duplicate(s) skipped, {invalid} invalid row(s) skipped."
    )


def cmd_summary(tracker, args):
    """Print category totals (and biggest expense), optionally for one month."""
    month = validate_month(args.month) if args.month else None
    totals = tracker.totals_by_category(month=month)
    if not totals:
        if month:
            print(f"No expenses found for {month}.")
        else:
            print("No expenses found. Run 'python main.py import data/expenses.csv' first.")
        return

    if month:
        print(f"\nSummary for {month}")
    print_grouped_totals(totals, heading="Category", sort_by_value=True)
    print_biggest_expense(tracker.biggest_expense(month=month))


def cmd_list(tracker, args):
    """List expenses stored in SQLite, optionally filtered by month."""
    month = validate_month(args.month) if args.month else None
    expenses = tracker.get_all(month=month)
    title = f"Expenses for {month}" if month else "All Expenses"
    print_expenses(expenses, title=title)


def cmd_add(tracker, args):
    """Add a new expense using flags or interactive prompts."""
    if args.date is None:
        date = prompt_validated("Date (YYYY-MM-DD)", validate_date)
    else:
        date = validate_date(args.date)

    if args.category is None:
        category = prompt_non_empty("Category")
    else:
        category = args.category.strip()
        if not category:
            raise ValueError("Category cannot be empty.")

    if args.description is None:
        description = prompt_non_empty("Description")
    else:
        description = args.description.strip()
        if not description:
            raise ValueError("Description cannot be empty.")

    if args.amount is None:
        amount = prompt_validated("Amount", validate_amount)
    else:
        amount = validate_amount(args.amount)

    expense = Expense(date, category, description, amount)
    expense_id = tracker.add_expense(expense)
    print(f"Added expense #{expense_id}: {expense.description} ({expense.amount:.2f})")


def cmd_search(tracker, args):
    """Search expenses by description keyword (case-insensitive)."""
    keyword = args.keyword.strip()
    if not keyword:
        raise ValueError("Search keyword cannot be empty.")

    matches = tracker.search(keyword)
    if not matches:
        print(f'No expenses found matching "{keyword}".')
        return
    print_expenses(matches, title=f'Search results for "{keyword}" ({len(matches)} found):')


def cmd_delete(tracker, args):
    """Delete an expense by its integer ID."""
    if args.id <= 0:
        raise ValueError("Expense ID must be a positive integer.")

    if tracker.delete_expense(args.id):
        print(f"Deleted expense #{args.id}.")
    else:
        print(f"Error: no expense found with ID {args.id}.")
        sys.exit(1)


def cmd_export(tracker, args):
    """Export expenses to CSV or category totals to JSON."""
    if args.format == "json":
        output_path = Path(args.output) if args.output else DEFAULT_REPORT_PATH
        export_report(output_path, tracker.totals_by_category())
        print(f"Exported category totals to {output_path}.")
    else:
        output_path = Path(args.output) if args.output else DEFAULT_EXPORT_CSV_PATH
        export_csv(output_path, tracker.get_all())
        print(f"Exported {len(tracker.get_all())} expense(s) to {output_path}.")


def print_menu():
    """Display the interactive menu options."""
    print("\n=== Expense Tracker (SQLite) ===")
    print("1) Show all")
    print("2) Totals by category")
    print("3) Biggest expense")
    print("4) Totals by month")
    print("5) Add expense")
    print("6) Search")
    print("7) Export report (JSON)")
    print("8) Delete by ID")
    print("9) Quit")


def run_menu(tracker):
    """Run the interactive terminal menu backed by SQLite."""
    expenses = tracker.get_all()
    print(f"Connected to {Path(tracker.db_path).name} ({len(expenses)} expenses).")

    while True:
        print_menu()
        choice = input("Choose an option (1-9): ").strip()

        if choice == "1":
            print_expenses(tracker.get_all())
        elif choice == "2":
            print_grouped_totals(
                tracker.totals_by_category(),
                heading="Category",
                sort_by_value=True,
            )
        elif choice == "3":
            print_biggest_expense(tracker.biggest_expense())
        elif choice == "4":
            print_grouped_totals(
                tracker.totals_by_month(),
                heading="Month",
                sort_by_value=False,
            )
        elif choice == "5":
            print("\nAdd New Expense")
            print("-" * 40)
            date = prompt_validated("Date (YYYY-MM-DD)", validate_date)
            category = prompt_non_empty("Category")
            description = prompt_non_empty("Description")
            amount = prompt_validated("Amount", validate_amount)
            expense = Expense(date, category, description, amount)
            expense_id = tracker.add_expense(expense)
            print(f"\nAdded expense #{expense_id}: {expense.description} ({expense.amount:.2f})")
        elif choice == "6":
            keyword = input("Search keyword: ").strip()
            if not keyword:
                print("Please enter a keyword to search.")
                continue
            matches = tracker.search(keyword)
            if not matches:
                print(f'No expenses found matching "{keyword}".')
            else:
                print_expenses(matches, title=f'Search results for "{keyword}" ({len(matches)} found):')
        elif choice == "7":
            export_report(DEFAULT_REPORT_PATH, tracker.totals_by_category())
            print(f"\nExported category totals to {DEFAULT_REPORT_PATH.name}.")
        elif choice == "8":
            raw_id = input("Expense ID to delete: ").strip()
            try:
                expense_id = int(raw_id)
                if expense_id <= 0:
                    raise ValueError
            except ValueError:
                print("Invalid ID. Please enter a positive integer.")
                continue
            if tracker.delete_expense(expense_id):
                print(f"Deleted expense #{expense_id}.")
            else:
                print(f"No expense found with ID {expense_id}.")
        elif choice == "9":
            print("Goodbye!")
            break
        else:
            print("Invalid option. Please enter a number from 1 to 9.")


def build_parser():
    """Create and configure the argparse CLI parser."""
    parser = argparse.ArgumentParser(
        description="CLI Expense Tracker backed by SQLite."
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    import_parser = subparsers.add_parser(
        "import", help="Import expenses from a CSV file into SQLite"
    )
    import_parser.add_argument("path", help="Path to the CSV file to import")

    summary_parser = subparsers.add_parser(
        "summary", help="Show category totals and biggest expense"
    )
    summary_parser.add_argument(
        "--month", help="Filter summary to a single month (YYYY-MM)"
    )

    list_parser = subparsers.add_parser(
        "list", help="List all stored expenses"
    )
    list_parser.add_argument(
        "--month", help="Filter expenses to a single month (YYYY-MM)"
    )

    add_parser = subparsers.add_parser(
        "add", help="Add a new expense (pass flags or answer prompts)"
    )
    add_parser.add_argument("--date", help="Date in YYYY-MM-DD format")
    add_parser.add_argument("--category", help="Expense category")
    add_parser.add_argument("--description", help="Short description")
    add_parser.add_argument("--amount", help="Expense amount (positive number)")

    search_parser = subparsers.add_parser(
        "search", help="Search expenses by description keyword (case-insensitive)"
    )
    search_parser.add_argument("keyword", help="Keyword to search for")

    delete_parser = subparsers.add_parser(
        "delete", help="Delete an expense by its ID"
    )
    delete_parser.add_argument("id", type=int, help="ID of the expense to delete")

    export_parser = subparsers.add_parser(
        "export", help="Export database records to CSV or category totals to JSON"
    )
    export_parser.add_argument(
        "--format",
        choices=("csv", "json"),
        required=True,
        help="Output format (csv or json)",
    )
    export_parser.add_argument(
        "--output",
        help="Output file path (default: expenses_export.csv or report.json)",
    )

    subparsers.add_parser(
        "menu", help="Open the interactive terminal menu"
    )

    return parser


def main():
    """Parse CLI arguments and dispatch to the matching command."""
    parser = build_parser()
    args = parser.parse_args()
    tracker = ExpenseTracker()

    try:
        if args.command == "import":
            cmd_import(tracker, args)
        elif args.command == "summary":
            cmd_summary(tracker, args)
        elif args.command == "list":
            cmd_list(tracker, args)
        elif args.command == "add":
            cmd_add(tracker, args)
        elif args.command == "search":
            cmd_search(tracker, args)
        elif args.command == "delete":
            cmd_delete(tracker, args)
        elif args.command == "export":
            cmd_export(tracker, args)
        elif args.command == "menu" or args.command is None:
            run_menu(tracker)
    except (FileNotFoundError, ValueError, sqlite3.Error, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
