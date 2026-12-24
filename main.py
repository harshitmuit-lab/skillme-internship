"""Interactive terminal menu for the CLI expense tracker."""

from datetime import datetime
from pathlib import Path

from storage import append_expense, export_report, load_expenses
from tracker import Expense, ExpenseTracker

DATA_PATH = Path(__file__).parent / "data" / "expenses.csv"
REPORT_PATH = Path(__file__).parent / "report.json"


def print_expenses(expenses, title=None):
    """Print expenses in aligned columns using Expense.__str__."""
    if not expenses:
        print("No expenses found.")
        return

    if title:
        print(f"\n{title}")
    print(f"\n{'Date':<12} {'Category':<15} {'Description':<30} {'Amount':>8}")
    print("-" * 68)
    total = 0.0
    for expense in expenses:
        print(expense)
        total += expense.amount
    print("-" * 68)
    print(f"{'Total':<59} {total:>8.2f}")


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


def prompt_date():
    """Prompt until the user enters a valid YYYY-MM-DD date."""
    while True:
        value = input("Date (YYYY-MM-DD): ").strip()
        try:
            datetime.strptime(value, "%Y-%m-%d")
            return value
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD (e.g., 2026-12-24).")


def prompt_amount():
    """Prompt until the user enters a valid positive number."""
    while True:
        raw = input("Amount: ").strip()
        try:
            amount = float(raw)
        except ValueError:
            print("Invalid amount. Please enter a number (e.g., 12.50).")
            continue
        if amount <= 0:
            print("Amount must be greater than zero.")
            continue
        return amount


def handle_add_expense(tracker, data_path):
    """Collect validated expense fields, append to CSV, and update tracker."""
    print("\nAdd New Expense")
    print("-" * 40)
    date = prompt_date()
    category = prompt_non_empty("Category")
    description = prompt_non_empty("Description")
    amount = prompt_amount()

    expense = Expense(date, category, description, amount)
    append_expense(data_path, expense)
    tracker.add_expense(expense)
    print(f"\nAdded expense: {expense.description} ({expense.amount:.2f})")


def handle_search(tracker):
    """Search expenses by keyword in description (case-insensitive)."""
    keyword = input("Search keyword: ").strip()
    if not keyword:
        print("Please enter a keyword to search.")
        return

    matches = tracker.search(keyword)
    if not matches:
        print(f'No expenses found matching "{keyword}".')
        return

    print_expenses(matches, title=f'Search results for "{keyword}" ({len(matches)} found):')


def handle_export_report(tracker, report_path):
    """Export category totals to a JSON report file."""
    category_totals = tracker.totals_by_category()
    export_report(report_path, category_totals)
    print(f"\nExported category totals to {report_path.name}.")


def print_menu():
    """Display the interactive menu options."""
    print("\n=== Expense Tracker ===")
    print("1) Show all")
    print("2) Totals by category")
    print("3) Biggest expense")
    print("4) Totals by month")
    print("5) Add expense")
    print("6) Search")
    print("7) Export report")
    print("8) Quit")


def main():
    """Load expense data and run the interactive terminal menu."""
    if not DATA_PATH.exists():
        print(f"Error: data file not found at {DATA_PATH}")
        return

    expenses, skipped = load_expenses(DATA_PATH)
    tracker = ExpenseTracker(expenses)

    if skipped:
        print(
            f"Loaded {len(tracker.expenses)} expenses from {DATA_PATH.name} "
            f"(skipped {skipped} invalid rows)."
        )
    else:
        print(f"Loaded {len(tracker.expenses)} expenses from {DATA_PATH.name}.")

    while True:
        print_menu()
        choice = input("Choose an option (1-8): ").strip()

        if choice == "1":
            print_expenses(tracker.expenses)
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
            handle_add_expense(tracker, DATA_PATH)
        elif choice == "6":
            handle_search(tracker)
        elif choice == "7":
            handle_export_report(tracker, REPORT_PATH)
        elif choice == "8":
            print("Goodbye!")
            break
        else:
            print("Invalid option. Please enter a number from 1 to 8.")


if __name__ == "__main__":
    main()
