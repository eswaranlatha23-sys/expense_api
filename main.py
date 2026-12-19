"""Part E: the waiter. Takes requests, asks the storekeeper and the chef, replies.
No open(), no json import and no SQL in this file.

Run from this folder (expense_api/):
    uvicorn main:app --reload
Then open http://127.0.0.1:8000/docs
"""

from typing import Literal, Optional

from fastapi import FastAPI, HTTPException

import repository
import service
from models import Expense, ExpenseOut, ExpenseUpdate

app = FastAPI(title="Expense Claims API")

Approval = Literal["AUTO_APPROVE", "MANAGER_REVIEW", "FINANCE_REVIEW", "INVALID"]


@app.get("/expenses", response_model=list[ExpenseOut])
def list_expenses(approval: Optional[Approval] = None) -> list[dict]:
    expenses = repository.get_all_expenses()
    if approval:
        expenses = service.filter_by_approval(expenses, approval)
    return [service.with_approval(expense) for expense in expenses]


@app.get("/expenses/{expense_id}", response_model=ExpenseOut)
def get_expense(expense_id: int) -> dict:
    expense = repository.get_expense(expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return service.with_approval(expense)


@app.post("/expenses", response_model=ExpenseOut)
def create_expense(expense: Expense) -> dict:
    if repository.get_expense(expense.id) is not None:
        raise HTTPException(status_code=400, detail=f"Expense {expense.id} already exists")
    saved = repository.add_expense(expense.model_dump())
    return service.with_approval(saved)


@app.put("/expenses/{expense_id}", response_model=ExpenseOut)
def update_expense(expense_id: int, expense: ExpenseUpdate) -> dict:
    saved = repository.update_expense(expense_id, expense.model_dump())
    if saved is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return service.with_approval(saved)


@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int) -> dict:
    if not repository.delete_expense(expense_id):
        raise HTTPException(status_code=404, detail="Expense not found")
    return {"deleted": expense_id}


@app.get("/summary")
def summary() -> dict:
    return service.summarize(repository.get_all_expenses())
