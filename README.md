# Expense Tracker (CLI)

A Python CLI expense tracker refactored into clean modules (`tracker.py`, `storage.py`, and `main.py`) with OOP classes, CSV validation, search, and JSON report export.

## Project Structure

```text
.
├── data/
│   └── expenses.csv
├── screenshots/
│   ├── expense-all.png
│   └── expense-summary.png
├── main.py
├── report.json
├── storage.py
├── tracker.py
└── README.md
```

- **`tracker.py`** — defines `Expense` (with `__str__` formatting) and `ExpenseTracker` (totals, grouping, biggest expense, and case-insensitive search)
- **`storage.py`** — handles CSV loading (cleaning whitespace, skipping invalid rows, returning a skipped count), CSV appending, and JSON report export
- **`main.py`** — runs the interactive terminal menu and input validation

## Requirements

- Python 3.8+ (uses only the standard library: `csv`, `datetime`, `json`, and `pathlib`)

## How to Run

From the project folder, run:

```bash
python main.py
```

## Menu Options

1. **Show all** — lists every valid expense in aligned columns with the grand total
2. **Totals by category** — groups spending by category (highest to lowest) with the overall total
3. **Biggest expense** — displays the single largest expense entry
4. **Totals by month** — groups spending by `YYYY-MM` with the overall total
5. **Add expense** — prompts for date, category, description, and amount (with validation) and appends the new row to `data/expenses.csv`
6. **Search** — finds expenses whose description matches a keyword (case-insensitive)
7. **Export report** — writes category totals to `report.json` using the `json` module
8. **Quit** — exits the program cleanly

## Sample Output (Week 1 baseline)

### Show all (option 1)

![Expense Tracker - Show all output](screenshots/expense-all.png)

### Summaries (options 2, 3, 4, and 5)

![Expense Tracker - Summary outputs](screenshots/expense-summary.png)

## Sample CSV Format & Cleanup

`data/expenses.csv` uses the columns `date,category,description,amount`:

```csv
date,category,description,amount
2026-10-03,Food,Grocery run at Fresh Market,54.20
2026-12-19,Food,Missing receipt amount,
2026-12-20,Transport,Bus fare typo,abc
2026-12-21,  Food  ,Bakery croissant,8.50
```

Rows with extra whitespace (like `  Food  `) are cleaned automatically, while rows with empty, non-numeric, or non-positive amounts are skipped and counted on startup.
