# Week 2 Homework: Answers

## 1. Row 7 has no employee. Pydantic accepts it and the chef marks it INVALID. Why is that split between the form and the chef?

The form (`models.py`) only checks that the data has the right **shape and types**: an id that is a number, an amount above 0. A missing employee is still a well-formed claim, so we keep it and store it. Deciding what happens to that claim is a **business rule**, and business rules belong to the chef (`service.py`), so the claim is kept, visible, and flagged `INVALID` instead of silently disappearing.

## 2. If the company moved from PostgreSQL to another database next month, which files would change and which would stay the same?

Only the storekeeper side changes: `database.py` (how to connect), `repository.py` (the SQL), `seed_db.py` and `schema.sql`, plus the `DATABASE_URL` in `.env`. `models.py`, `service.py`, `main.py` and `load_csv.py` stay the same, because they never know where the data is stored.

## 3. Why do we write `WHERE id = %s` with a tuple, instead of putting the id inside the SQL string with an f-string?

With `%s` the driver sends the value **separately** from the SQL, so it is always treated as data, never as SQL code. With an f-string, a value like `1; DROP TABLE expenses` becomes part of the command and runs (SQL injection). Placeholders also handle quoting, `None` (NULL) and Decimal types correctly.
