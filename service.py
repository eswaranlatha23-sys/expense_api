"""Part C: the chef. Business rules only: no file access, no database, no FastAPI."""

from decimal import Decimal

INVALID = "INVALID"
FINANCE_REVIEW = "FINANCE_REVIEW"
MANAGER_REVIEW = "MANAGER_REVIEW"
AUTO_APPROVE = "AUTO_APPROVE"


def determine_approval(expense: dict) -> str:
    """Return the approval for one expense. The first rule that matches wins."""
    employee = expense.get("employee")
    amount = expense["amount"]  # float from JSON, Decimal from PostgreSQL: both compare fine

    if employee is None or not str(employee).strip():
        return INVALID
    if amount > 50000:
        return FINANCE_REVIEW
    if amount >= 10000:
        return MANAGER_REVIEW
    if expense["category"] == "EQUIPMENT" and amount >= 5000:
        return MANAGER_REVIEW
    return AUTO_APPROVE


def with_approval(expense: dict) -> dict:
    """Return a copy of the expense with its approval added."""
    return {**expense, "approval": determine_approval(expense)}


def filter_by_approval(expenses: list[dict], approval: str) -> list[dict]:
    """Bonus: only the expenses with this approval."""
    return [expense for expense in expenses if determine_approval(expense) == approval]


def summarize(expenses: list[dict]) -> dict:
    """Totals overall, per approval, and per category."""
    by_approval = {AUTO_APPROVE: 0, MANAGER_REVIEW: 0, FINANCE_REVIEW: 0, INVALID: 0}
    by_category: dict[str, Decimal] = {}
    total = Decimal("0")

    for expense in expenses:
        # Add up as Decimal so money totals have no float rounding errors.
        amount = Decimal(str(expense["amount"]))
        total += amount
        by_approval[determine_approval(expense)] += 1
        by_category[expense["category"]] = by_category.get(expense["category"], Decimal("0")) + amount

    return {
        "total_claims": len(expenses),
        "total_amount": round(float(total), 2),
        "by_approval": by_approval,
        "by_category": {category: round(float(amount), 2) for category, amount in by_category.items()},
    }
