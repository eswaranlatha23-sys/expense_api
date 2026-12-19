# Expense Claims API (Week 2 Homework)

A FastAPI app that turns a CSV file of expense claims into clean, validated data stored in PostgreSQL, then serves it through a REST API with approval rules.

## How the data flows

```
data/expenses.csv ──> load_csv.py ──> data/expenses.json ──> seed_db.py ──> PostgreSQL (expensedb)
                                                                                 ▲
Client ──> main.py ──> service.py   (business rules)                             │
              │                                                                  │
              ├──> repository.py ──> database.py ────────────────────────────────┘
              └──> models.py        (request validation)
```

The project follows the "restaurant" layers from class:

| Layer | Role | File |
|---|---|---|
| Waiter | takes requests and sends replies | `main.py` |
| Order form | defines what a valid expense looks like | `models.py` |
| Chef | applies the business rules | `service.py` |
| Storekeeper | the only code that talks to the database | `repository.py` |
| Store room | holds the data | PostgreSQL `expenses` table |

---

## The files

### `data/` folder

| File | What it is |
|---|---|
| `expenses.csv` | The input: 16 expense claims, 3 of them bad (amount `abc`, a negative amount, a duplicate id). |
| `expenses.json` | Created by `load_csv.py`: the 13 clean records. |
| `schema.sql` | Creates the `expenses` table. `amount` has `CHECK (amount > 0)`, so the database itself refuses bad amounts. |
| `seed.sql` | Optional shortcut from the homework pack: the 13 good rows as SQL. Not needed, because `seed_db.py` works. |
| `create_expensedb.sql` | Creates the `expensedb` database (owned by `fde_user`) and runs `schema.sql`. Safe to run more than once. |

### `load_csv.py`: CSV to JSON (Part A)

Reads `data/expenses.csv` with `csv.DictReader` and writes `data/expenses.json`.

- Converts `id` to `int` and `amount` to `float` inside `try/except ValueError`. A row that can't be converted is skipped (id 9, amount `abc`).
- Skips a row whose amount is zero or negative (id 10, `-250`).
- Skips a row whose id was already loaded, keeping the first one (the second id 5).
- Turns an empty employee into `None` (JSON `null`) but keeps the row, so the chef can mark it `INVALID` later (id 7).
- Gives every record `"status": "PENDING"`.

Prints: `Loaded 13, skipped 3 (ids 9, 10, 5)`

### `models.py`: the order form (Part B)

Pydantic models. FastAPI uses them to check every request body before any of our code runs. A bad body gets an automatic **422** with a clear message.

| Model | Used for | Fields |
|---|---|---|
| `Expense` | `POST` body | `id`, `employee`, `category`, `amount`, `status` |
| `ExpenseUpdate` | `PUT` body (no `id`, which comes from the URL) | `employee`, `category`, `amount`, `status` |
| `ExpenseOut` | Every reply | the stored fields plus `approval` |

Rules on the fields:
- `id`: whole number, greater than 0.
- `employee`: optional, up to 100 characters.
- `category`: must be `TRAVEL`, `MEALS`, `EQUIPMENT` or `TRAINING` (a `Literal`).
- `amount`: greater than 0, and small enough to fit the `NUMERIC(12, 2)` column.
- `status`: up to 30 characters, default `PENDING`.

`ExpenseOut` sets `amount: float`, because PostgreSQL returns amounts as `Decimal`. Without it, FastAPI would send them as text (`"4200.00"`) instead of numbers.

### `service.py`: the chef (Part C)

Business rules only: no files, no database, no FastAPI.

- **`determine_approval(expense)`** returns the approval. The first matching rule wins:

  | Order | Rule | Approval |
  |---|---|---|
  | 1 | no employee | `INVALID` |
  | 2 | amount greater than 50000 | `FINANCE_REVIEW` |
  | 3 | amount 10000 or more | `MANAGER_REVIEW` |
  | 4 | category `EQUIPMENT` and amount 5000 or more | `MANAGER_REVIEW` |
  | 5 | anything else | `AUTO_APPROVE` |

  Boundaries: exactly 50000 is `MANAGER_REVIEW`, exactly 10000 is `MANAGER_REVIEW`, `EQUIPMENT` 5000 is `MANAGER_REVIEW` but `EQUIPMENT` 4999.99 is `AUTO_APPROVE`.

- **`with_approval(expense)`** returns a copy of the expense with an `approval` key added.
- **`filter_by_approval(expenses, approval)`** keeps only the expenses with that approval (bonus).
- **`summarize(expenses)`** returns the total number of claims, the total amount, the count per approval and the amount per category. Totals are added up as `Decimal`, so money has no float rounding errors.

### `database.py`: the connection (Part D)

Loads `.env` with `load_dotenv`, reads `DATABASE_URL`, and provides `get_connection()`, which returns `psycopg.connect(DATABASE_URL, row_factory=dict_row)`. `dict_row` makes every row come back as a dictionary, like `{"id": 1, "employee": "Asha Raman", ...}`.

### `seed_db.py`: loads the database (Part D)

Reads `data/expenses.json`, checks each record with the `Expense` model, and inserts it into the `expenses` table using `%s` placeholders.

- `ON CONFLICT (id) DO NOTHING` means running it twice never creates duplicates. The second run prints `Inserted 0, already there 13`.
- All inserts happen in one transaction: they're all saved together, or none are.

### `repository.py`: the storekeeper (Part D)

The **only** file that talks to PostgreSQL. It has no business rules. Every value goes in through `%s` placeholders, never into the SQL text (no SQL injection).

| Function | SQL | Returns |
|---|---|---|
| `get_all_expenses()` | `SELECT * ... ORDER BY id` | list of dicts |
| `get_expense(expense_id)` | `SELECT * ... WHERE id = %s` | one dict, or `None` |
| `add_expense(expense)` | `INSERT ... RETURNING *` | the saved row |
| `update_expense(expense_id, expense)` | `UPDATE ... WHERE id = %s RETURNING *` | the updated row, or `None` (bonus) |
| `delete_expense(expense_id)` | `DELETE ... WHERE id = %s` | `True` if a row was deleted, else `False` (uses `rowcount`) |

### `main.py`: the waiter (Part E)

The FastAPI app. It has no `open()`, no `json` import and no SQL. It only takes the request, asks the repository and the service, and replies.

| Method and path | What it does | Replies |
|---|---|---|
| `GET /expenses` | every expense with its `approval`; optional `?approval=MANAGER_REVIEW` filter (bonus) | 200 |
| `GET /expenses/{id}` | one expense with its `approval` | 200, or 404 |
| `POST /expenses` | saves a new expense (body: `Expense`) | 200 with `approval`, 400 if the id exists, 422 for a bad body |
| `PUT /expenses/{id}` | replaces employee, category, amount and status (bonus) | 200, 404, or 422 |
| `DELETE /expenses/{id}` | removes the expense | 200 `{"deleted": id}`, or 404 |
| `GET /summary` | totals from `service.summarize()` | 200 |

### Setup and project files

| File | What it is |
|---|---|
| `create_database.ps1` | One-time setup: runs `data/create_expensedb.sql` with psql as the `postgres` superuser (asks for its password). |
| `.env.example` | Template for `.env`: `DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/expensedb` |
| `.env` | Your real settings, with your password. **Never commit or submit it.** |
| `.gitignore` | Keeps `.env`, `__pycache__/` and `.venv/` out of git. |
| `requirements.txt` | The packages to install. |
| `ANSWERS.md` | Answers to the three Part G questions. |

---

## How to run

```bash
# 1. Install the packages (in your virtual environment)
pip install -r requirements.txt

# 2. Create the database and table (once; asks for the postgres password)
powershell -ExecutionPolicy Bypass -File create_database.ps1

# 3. Create .env from .env.example and put in your user and password

# 4. Clean the CSV and load the database
python load_csv.py       # Loaded 13, skipped 3 (ids 9, 10, 5)
python seed_db.py        # Inserted 13, already there 0. Rows in table: 13

# 5. Start the API, then open http://127.0.0.1:8000/docs
uvicorn main:app --reload
```

Run every command from inside the `expense_api/` folder.

## Expected results

`GET /summary` before any POST or DELETE:

```json
{
  "total_claims": 13,
  "total_amount": 240550.48,
  "by_approval": {"AUTO_APPROVE": 5, "MANAGER_REVIEW": 5, "FINANCE_REVIEW": 2, "INVALID": 1},
  "by_category": {"TRAVEL": 71200.0, "MEALS": 2350.5, "EQUIPMENT": 96999.99, "TRAINING": 69999.99}
}
```

A sample body for `POST /expenses`:

```json
{"id": 20, "employee": "Test User", "category": "TRAVEL", "amount": 60000}
```

This returns `"approval": "FINANCE_REVIEW"`. Posting the same body again gives 400.
