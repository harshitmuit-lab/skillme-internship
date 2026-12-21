# Expense Tracker (CLI)

A beginner-friendly Python program that reads expenses from a CSV file and displays formatted summaries in the terminal.

## Project Structure

```text
.
├── data/
│   └── expenses.csv
├── screenshots/
│   ├── expense-all.png
│   └── expense-summary.png
├── main.py
└── README.md
```

## Requirements

- Python 3.8+ (uses only the standard library: `csv` and `pathlib`)

## How to Run

From the project folder, run:

```bash
python main.py
```

## Menu Options

1. **Show all** — lists every expense in aligned columns with the grand total
2. **Totals by category** — groups spending by category (highest to lowest) with the overall total
3. **Biggest expense** — displays the single largest expense entry
4. **Totals by month** — groups spending by `YYYY-MM` with the overall total (stretch goal)
5. **Quit** — exits the program cleanly

## Sample Output

### Show all (option 1)

![Expense Tracker - Show all output](screenshots/expense-all.png)

### Summaries (options 2, 3, 4, and 5)

![Expense Tracker - Summary outputs](screenshots/expense-summary.png)

## Sample CSV Format

`data/expenses.csv` uses the columns `date,category,description,amount`, for example:

```csv
date,category,description,amount
2026-10-03,Food,Grocery run at Fresh Market,54.20
```
