"""Part D: copy the records from data/expenses.json into the expenses table.

Safe to run more than once: rows whose id is already in the table are skipped.
"""

import json
from pathlib import Path

from database import get_connection
from models import Expense

JSON_FILE = Path(__file__).parent / "data" / "expenses.json"


def seed() -> None:
    with open(JSON_FILE, encoding="utf-8") as f:
        records = json.load(f)

    inserted = 0
    with get_connection() as conn:  # one transaction: all rows are saved together, or none
        with conn.cursor() as cur:
            for record in records:
                expense = Expense(**record)  # same checks as the API
                cur.execute(
                    "INSERT INTO expenses (id, employee, category, amount, status) "
                    "VALUES (%s, %s, %s, %s, %s) "
                    "ON CONFLICT (id) DO NOTHING",
                    (expense.id, expense.employee, expense.category, expense.amount, expense.status),
                )
                inserted += cur.rowcount  # 1 if inserted, 0 if the id was already there
            total = cur.execute("SELECT COUNT(*) AS n FROM expenses").fetchone()["n"]

    print(f"Inserted {inserted}, already there {len(records) - inserted}. Rows in table: {total}")


if __name__ == "__main__":
    seed()
