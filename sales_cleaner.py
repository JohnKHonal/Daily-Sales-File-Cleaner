"""
Project 1: Daily Sales File Cleaner (Bronze, Silver, Gold)
Takes a messy sales file, cleans it, and produces a clear daily report.
Needs: Python 3.10+ (standard library only)
"""

import csv
from pathlib import Path

# ---------- Settings ----------
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RAW_FILE = DATA_DIR / "sales_raw.csv"
CLEAN_FILE = DATA_DIR / "sales_clean.csv"
REJECTED_FILE = DATA_DIR / "sales_rejected.csv"
REPORT_FILE = DATA_DIR / "sales_report.csv"
SPIKE_FACTOR = 1.5

RAW_DATA = """order_id,date,product,price,quantity
1001,2026-11-01,mouse,450,1
1002,2026-11-01,KEYBOARD,1200,2
1003,2026-11-01,  headphones ,1500,3
1004,2026-11-01,Monitor,8500,1
1005,2026-11-01,webcam,2300,2
1006,2026-11-01,PEN DRIVE,350,3
1007,2026-11-01,  mouse ,450,1
1008,2026-11-02,Keyboard,1200,2
1009,2026-11-02,headphones,1500,3
1010,2026-11-02,MONITOR,8500,1
1011,2026-11-02,  webcam ,,2
1012,2026-11-02,Pen Drive,350,3
1013,2026-11-02,mouse,450,1
1014,2026-11-02,KEYBOARD,1200,2
1015,2026-11-03,  headphones ,1500,3
1016,2026-11-03,Monitor,8500,1
1017,2026-11-03,webcam,2300,2
1018,2026-11-03,PEN DRIVE,350,3
1019,2026-11-03,  mouse ,450,1
1020,2026-11-03,Keyboard,1200,2
1021,2026-11-03,headphones,1500,3
1022,2026-11-04,MONITOR,8500,1
1023,2026-11-04,  webcam ,2300,2
1024,2026-11-04,Pen Drive,350,3
1025,2026-11-04,mouse,450,1
1026,2026-11-04,KEYBOARD,1200,2
1027,2026-11-04,  headphones ,1500,3
1028,2026-11-04,Monitor,8500,1
1029,2026-11-04,webcam,2300,2
1030,2026-11-05,PEN DRIVE,350,3
1031,2026-11-05,  mouse ,450,1
1032,2026-11-05,Keyboard,1200,2
1033,2026-11-05,headphones,1500,3
1034,2026-11-05,MONITOR,8500,6
1035,2026-11-05,  webcam ,2300,2
1036,2026-11-05,Pen Drive,350,3
1037,2026-11-06,mouse,450,1
1038,2026-11-06,KEYBOARD,1200,2
1039,2026-11-06,  headphones ,1500,3
1040,2026-11-06,Monitor,8500,1
1041,2026-11-06,webcam,abc,2
1042,2026-11-06,PEN DRIVE,350,3
1043,2026-11-06,  mouse ,450,1
1044,2026-11-07,Keyboard,1200,2
1045,2026-11-07,headphones,1500,3
1046,2026-11-07,MONITOR,8500,1
1047,2026-11-07,  webcam ,2300,2
1048,2026-11-07,Pen Drive,350,3
1049,2026-11-07,mouse,450,1
1050,2026-11-07,KEYBOARD,1200,2
"""


# ---------- Setup ----------
def create_raw_file() -> None:
    """Write data/sales_raw.csv (the nightly file) fresh on every run."""
    DATA_DIR.mkdir(exist_ok=True)
    RAW_FILE.write_text(RAW_DATA, encoding="utf-8")
    print(f"Created {RAW_FILE}")


# ---------- Bronze: read raw data exactly as it is ----------
def bronze_read(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---------- Silver: clean and validate ----------
def clean_row(row: dict) -> tuple[dict | None, str | None]:
    """Return (clean_row, None) if valid, or (None, reason) if rejected."""
    product = " ".join(row["product"].split()).lower()
    price_text = row["price"].strip()
    qty_text = row["quantity"].strip()

    if not product:
        return None, "Missing product"
    if price_text == "":
        return None, "Empty price"
    try:
        price = float(price_text)
    except ValueError:
        return None, f"Price is not a number: '{price_text}'"
    try:
        quantity = int(qty_text)
    except ValueError:
        return None, f"Quantity is not a number: '{qty_text}'"
    if price <= 0 or quantity <= 0:
        return None, "Price and quantity must be positive"

    return {
        "order_id": row["order_id"].strip(),
        "date": row["date"].strip(),
        "product": product,
        "price": price,
        "quantity": quantity,
        "sales": round(price * quantity, 2),
    }, None


def silver_clean(raw_rows: list[dict]) -> tuple[list[dict], list[dict]]:
    good, rejected = [], []
    for row in raw_rows:
        cleaned, reason = clean_row(row)
        if cleaned:
            good.append(cleaned)
        else:
            rejected.append({**row, "reason": reason})
    return good, rejected


# ---------- Gold: business report ----------
def total_by(rows: list[dict], key: str) -> dict:
    totals = {}
    for r in rows:
        totals[r[key]] = totals.get(r[key], 0) + r["sales"]
    return totals


def gold_report(good: list[dict]) -> tuple[dict, dict, float, list[str]]:
    by_product = total_by(good, "product")
    by_day = total_by(good, "date")
    average = sum(by_day.values()) / len(by_day)
    spikes = [day for day, total in by_day.items() if total > SPIKE_FACTOR * average]
    return by_product, by_day, average, spikes


# ---------- Save files ----------
def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def save_report(by_product: dict, by_day: dict, spikes: list[str]) -> None:
    rows = []
    for product, total in sorted(by_product.items(), key=lambda x: x[1], reverse=True):
        rows.append({"type": "product", "name": product, "total_sales": total, "alert": ""})
    for day, total in sorted(by_day.items()):
        alert = "SPIKE" if day in spikes else ""
        rows.append({"type": "day", "name": day, "total_sales": total, "alert": alert})
    write_csv(REPORT_FILE, rows, ["type", "name", "total_sales", "alert"])


# ---------- Main ----------
def main() -> None:
    print("=== Daily Sales File Cleaner ===")
    create_raw_file()

    raw_rows = bronze_read(RAW_FILE)                       # Bronze
    good, rejected = silver_clean(raw_rows)                # Silver
    by_product, by_day, average, spikes = gold_report(good)  # Gold

    write_csv(CLEAN_FILE, good, ["order_id", "date", "product", "price", "quantity", "sales"])
    write_csv(REJECTED_FILE, rejected, ["order_id", "date", "product", "price", "quantity", "reason"])
    save_report(by_product, by_day, spikes)

    print(f"\nGood rows: {len(good)} | Rejected rows: {len(rejected)}")
    for r in rejected:
        print(f"  Rejected order {r['order_id']}: {r['reason']}")

    print("\nTop products by sales")
    print(f"{'Product':<12}{'Sales (Rs.)':>14}")
    print("-" * 26)
    for product, total in sorted(by_product.items(), key=lambda x: x[1], reverse=True):
        print(f"{product:<12}{total:>14,.2f}")

    print(f"\nAverage daily sales: Rs. {average:,.2f}")
    for day in spikes:
        print(f"ALERT: {day} sales Rs. {by_day[day]:,.2f} is "
              f"{by_day[day] / average:.1f}x the daily average")

    print("\nSaved files:")
    for path in (CLEAN_FILE, REJECTED_FILE, REPORT_FILE):
        print(f"  {path}")


if __name__ == "__main__":
    main()
