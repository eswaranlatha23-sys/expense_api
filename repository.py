"""Part D: the storekeeper. The ONLY file that talks to PostgreSQL. No business rules here.

Values always go in through %s placeholders, never into the SQL text.
"""

from typing import Optional

from database import get_connection


def get_all_expenses() -> list[dict]:
    with get_connection() as conn:
        return conn.execute("SELECT * FROM expenses ORDER BY id").fetchall()


def get_expense(expense_id: int) -> Optional[dict]:
    """One expense, or None if there is no row with this id."""
    with get_connection() as conn:
        return conn.execute("SELECT * FROM expenses WHERE id = %s", (expense_id,)).fetchone()


def add_expense(expense: dict) -> dict:
    """Insert a row and return it as saved."""
    with get_connection() as conn:  # commits when the block ends without an error
        return conn.execute(
            "INSERT INTO expenses (id, employee, category, amount, status) "
            "VALUES (%s, %s, %s, %s, %s) RETURNING *",
            (expense["id"], expense["employee"], expense["category"], expense["amount"], expense["status"]),
        ).fetchone()


def update_expense(expense_id: int, expense: dict) -> Optional[dict]:
    """Bonus: replace every field except the id. Returns the new row, or None if there is none."""
    with get_connection() as conn:
        return conn.execute(
            "UPDATE expenses SET employee = %s, category = %s, amount = %s, status = %s "
            "WHERE id = %s RETURNING *",
            (expense["employee"], expense["category"], expense["amount"], expense["status"], expense_id),
        ).fetchone()


def delete_expense(expense_id: int) -> bool:
    """True if a row was deleted, False if there was no row with this id."""
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM expenses WHERE id = %s", (expense_id,))
        return cur.rowcount > 0
