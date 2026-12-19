"""Part A: read data/expenses.csv, clean it, and write data/expenses.json."""

import csv
import json
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
CSV_FILE = DATA_DIR / "expenses.csv"
JSON_FILE = DATA_DIR / "expenses.json"


def load_expenses(csv_path: Path = CSV_FILE) -> tuple[list[dict], list[str]]:
    """Return (good records, ids of skipped rows in the order they were found)."""
    loaded: list[dict] = []
    skipped: list[str] = []
    seen_ids: set[int] = set()

    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                expense_id = int(row["id"])
                amount = float(row["amount"])
            except (ValueError, TypeError):
                skipped.append(row["id"])  # e.g. amount "abc"
                continue

            if amount <= 0:
                skipped.append(str(expense_id))  # zero or negative amount
                continue
            if expense_id in seen_ids:
                skipped.append(str(expense_id))  # duplicate id: keep the first one
                continue

            seen_ids.add(expense_id)
            employee = (row["employee"] or "").strip()
            loaded.append({
                "id": expense_id,
                "employee": employee or None,  # empty becomes null, the chef marks it INVALID
                "category": row["category"].strip(),
                "amount": amount,
                "status": "PENDING",
            })
    return loaded, skipped


def main() -> None:
    expenses, skipped = load_expenses()
    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(expenses, f, indent=2)
    print(f"Loaded {len(expenses)}, skipped {len(skipped)} (ids {', '.join(skipped)})")


if __name__ == "__main__":
    main()
