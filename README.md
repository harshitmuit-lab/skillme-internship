# Expense Tracker (CLI + SQLite)

A Python CLI expense tracker backed by **SQLite (`sqlite3`)** with **command-line subcommands (`argparse`)**, parameterized SQL queries, CSV import/export, JSON reporting, and graceful error handling.

## Project Structure

```text
.
├── data/
│   └── expenses.csv
├── screenshots/
│   ├── expense-all.png
│   └── expense-summary.png
├── db.py
├── expenses.db
├── main.py
├── report.json
├── storage.py
├── tracker.py
└── README.md
```

- **`db.py`** — connects to `expenses.db`, creates the `expenses` table, runs parameterized SQL queries (`?` placeholders, `GROUP BY category`, `WHERE date LIKE ?`), handles idempotent CSV import, and supports deletion
- **`tracker.py`** — defines `Expense` (with category `.strip().title()` normalization and `__str__`) and `ExpenseTracker` backed by SQLite
- **`storage.py`** — validates and cleans CSV rows (reused by `db.import_csv()`), exports CSV, and writes `report.json`
- **`main.py`** — provides `argparse` subcommands, friendly one-line error messages, and the interactive menu

## Requirements

- Python 3.8+ (standard library only: `argparse`, `csv`, `datetime`, `json`, `pathlib`, `sqlite3`)

## Quick Start

1. Import the sample CSV into SQLite (safe to re-run — duplicates and invalid rows are skipped):

```bash
python main.py import data/expenses.csv
```

2. View the spending summary:

```bash
python main.py summary
```

3. See all available commands:

```bash
python main.py --help
```

## Commands

| Command | Description |
| --- | --- |
| `python main.py import data/expenses.csv` | Import expenses from a CSV file into `expenses.db` (skips duplicates and invalid rows) |
| `python main.py summary` | Print category totals (`GROUP BY category`), overall total, and biggest expense |
| `python main.py summary --month 2026-12` | Filter summary to a single month (`WHERE date LIKE ?`) |
| `python main.py list [--month YYYY-MM]` | List stored expenses with their database ID |
| `python main.py add [--date ...] [--category ...] [--description ...] [--amount ...]` | Add a new expense via flags or interactive prompts |
| `python main.py search <keyword>` | Case-insensitive search across descriptions |
| `python main.py delete <id>` | Delete an expense by its ID |
| `python main.py export --format csv [--output PATH]` | Export database records back to CSV |
| `python main.py export --format json [--output PATH]` | Export category totals to JSON |
| `python main.py menu` (or `python main.py`) | Open the interactive terminal menu |

## Error Handling

Missing files, empty/wrong CSV columns, invalid dates/months, bad amounts, and missing IDs print a clear one-line error message (`Error: ...`) and exit cleanly instead of showing a traceback.

## Sample Output (Week 1 baseline)

### Show all

![Expense Tracker - Show all output](screenshots/expense-all.png)

### Summaries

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

Rows with extra whitespace (like `  Food  `) are cleaned automatically (`.strip().title()`), while rows with empty, non-numeric, or non-positive amounts are skipped and counted.
