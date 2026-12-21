"""Terminal expense tracker that reads a CSV file and prints summary totals."""

import csv
from pathlib import Path

DATA_PATH = Path(__file__).parent / "data" / "expenses.csv"


def load_expenses(path):
    """Read expenses from a CSV file and return a list of dictionaries."""
    expenses = []
    with open(path, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            expenses.append(
                {
                    "date": row["date"].strip(),
                    "category": row["category"].strip(),
                    "description": row["description"].strip(),
                    "amount": float(row["amount"]),
                }
            )
    return expenses


def total_spent(expenses):
    """Return the sum of all expense amounts."""
    return sum(expense["amount"] for expense in expenses)


def group_totals(expenses, key_fn):
    """Sum expense amounts grouped by the key returned from key_fn."""
    totals = {}
    for expense in expenses:
        key = key_fn(expense)
        totals[key] = totals.get(key, 0.0) + expense["amount"]
    return totals


def totals_by_category(expenses):
    """Return a dictionary mapping each category to its total amount."""
    return group_totals(expenses, lambda expense: expense["category"])


def totals_by_month(expenses):
    """Return a dictionary mapping each YYYY-MM month to its total amount."""
    return group_totals(expenses, lambda expense: expense["date"][:7])


def biggest_expense(expenses):
    """Return the single expense dictionary with the largest amount, or None."""
    if not expenses:
        return None
    return max(expenses, key=lambda expense: expense["amount"])


def print_expenses(expenses):
    """Print every expense row in aligned columns with a grand total."""
    if not expenses:
        print("No expenses found.")
        return

    print(f"\n{'Date':<12} {'Category':<15} {'Description':<30} {'Amount':>8}")
    print("-" * 68)
    for expense in expenses:
        print(
            f"{expense['date']:<12} "
            f"{expense['category']:<15} "
            f"{expense['description']:<30} "
            f"{expense['amount']:>8.2f}"
        )
    print("-" * 68)
    print(f"{'Total':<59} {total_spent(expenses):>8.2f}")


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
    """Print the single largest expense entry."""
    if expense is None:
        print("No expenses found.")
        return

    print("\nBiggest Expense")
    print("-" * 40)
    print(f"{'Date':<12}: {expense['date']}")
    print(f"{'Category':<12}: {expense['category']}")
    print(f"{'Description':<12}: {expense['description']}")
    print(f"{'Amount':<12}: {expense['amount']:.2f}")


def print_menu():
    """Display the interactive menu options."""
    print("\n=== Expense Tracker ===")
    print("1) Show all")
    print("2) Totals by category")
    print("3) Biggest expense")
    print("4) Totals by month")
    print("5) Quit")


def main():
    """Load expense data and run the interactive terminal menu."""
    if not DATA_PATH.exists():
        print(f"Error: data file not found at {DATA_PATH}")
        return

    expenses = load_expenses(DATA_PATH)
    print(f"Loaded {len(expenses)} expenses from {DATA_PATH.name}.")

    while True:
        print_menu()
        choice = input("Choose an option (1-5): ").strip()

        if choice == "1":
            print_expenses(expenses)
        elif choice == "2":
            print_grouped_totals(
                totals_by_category(expenses),
                heading="Category",
                sort_by_value=True,
            )
        elif choice == "3":
            print_biggest_expense(biggest_expense(expenses))
        elif choice == "4":
            print_grouped_totals(
                totals_by_month(expenses),
                heading="Month",
                sort_by_value=False,
            )
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid option. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()
