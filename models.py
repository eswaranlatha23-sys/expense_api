"""Part B: the order form. The limits match the columns in data/schema.sql."""

from typing import Literal, Optional

from pydantic import BaseModel, Field

# Bonus: only these categories are accepted. Anything else gets a 422.
Category = Literal["TRAVEL", "MEALS", "EQUIPMENT", "TRAINING"]


class ExpenseUpdate(BaseModel):
    """Body for PUT (bonus): every field except the id, which comes from the URL."""

    employee: Optional[str] = Field(default=None, max_length=100, examples=["Test User"])
    category: Category
    amount: float = Field(gt=0, lt=10_000_000_000, examples=[60000])  # NUMERIC(12, 2) holds up to 9,999,999,999.99
    status: str = Field(default="PENDING", max_length=30)


class Expense(ExpenseUpdate):
    """Body for POST: the full expense, including its own id."""

    id: int = Field(gt=0, examples=[20])


class ExpenseOut(BaseModel):
    """What the API sends back. amount: float turns PostgreSQL's Decimal into a plain JSON number."""

    id: int
    employee: Optional[str]
    category: str
    amount: float
    status: str
    approval: str
