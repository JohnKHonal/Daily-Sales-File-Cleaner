# Project 1: Daily Sales File Cleaner (Bronze, Silver, Gold)

Take a messy sales file, clean it, and produce a clear daily report.

## Real-life situation
An online shop sends a sales file every night. It has extra spaces, missing prices and wrong text.
The manager needs a clean report in the morning.

## Requirements
- Python 3.10 or newer
- VS Code (or any editor)
- No extra libraries (standard library only)

## Folder structure
```
project1_sales_cleaner/
├── sales_cleaner.py
└── data/                  (created automatically)
    ├── sales_raw.csv      (input - Bronze)
    ├── sales_clean.csv    (output - Silver)
    ├── sales_rejected.csv (output - bad rows with reason)
    └── sales_report.csv   (output - Gold)
```

## How to run
1. Create a folder `project1_sales_cleaner` and save the code as `sales_cleaner.py` inside it.
2. Open a terminal in that folder.
3. Run:
   ```
   python sales_cleaner.py
   ```

> Always run the saved file. Do not run unsaved code, or the output files go to a temp folder.

## Input data
`sales_raw.csv` (50 rows, 7 days) with columns: `order_id, date, product, price, quantity`

Bad data added on purpose:
| Problem | Example |
|---|---|
| Extra spaces | `"  headphones "` |
| Mixed case | `KEYBOARD`, `Pen Drive` |
| Empty price | order 1011 |
| Text price | order 1041 → `abc` |
| Sales spike | 6 monitors on 2026-11-05 |

## How it works
| Layer | What happens |
|---|---|
| **Bronze** | Read the raw CSV exactly as it is |
| **Silver** | Trim spaces, lowercase product names, convert price and quantity to numbers, reject bad rows with a reason |
| **Gold** | Total sales per product, total sales per day, flag days above 1.5 × average |

## Expected output
```
Good rows: 48 | Rejected rows: 2
  Rejected order 1011: Empty price
  Rejected order 1041: Price is not a number: 'abc'

Top products by sales
monitor         110,500.00
headphones       36,000.00
...
ALERT: 2026-11-05 sales Rs. 65,050.00 is 2.2x the daily average
```

## Output files
| File | Contents |
|---|---|
| `sales_clean.csv` | Clean rows with a `sales` column (price × quantity) |
| `sales_rejected.csv` | Original bad rows plus a `reason` column |
| `sales_report.csv` | Product totals, day totals, and `SPIKE` alerts |

## Python concepts used
`csv`, dictionaries, loops, `try/except`, functions, file writing

## Extra challenge
Load `sales_clean.csv` into a SQLite database (`sqlite3` module) and run one SQL query, for example:
```sql
SELECT product, SUM(sales) FROM sales GROUP BY product ORDER BY 2 DESC;
```

## Job link
**Data Engineer.** Bronze → Silver → Gold is the same layered idea used in real data platforms.
Raw data is kept unchanged, bad rows are kept with reasons rather than silently deleted,
and only clean data reaches the business report.
