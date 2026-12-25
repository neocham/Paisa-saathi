"""SQLite storage: one list of expenses that every feature shares."""
import math
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone

PATH = "expenses.db"
IST = timezone(timedelta(hours=5, minutes=30))


def connect():
    conn = sqlite3.connect(PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("""CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY, day TEXT, item TEXT, category TEXT,
        amount REAL, source TEXT)""")
    return conn


def add(item, category, amount, source):
    amount = float(amount)
    if not math.isfinite(amount) or amount <= 0:
        raise ValueError("I could not find a valid amount.")
    with closing(connect()) as conn, conn:
        conn.execute("INSERT INTO expenses(day,item,category,amount,source) VALUES(?,?,?,?,?)",
                     (datetime.now(IST).date().isoformat(), str(item)[:100],
                      str(category)[:40], amount, source))


def delete(expense_id):
    with closing(connect()) as conn, conn:
        conn.execute("DELETE FROM expenses WHERE id=?", (expense_id,))


def summary(budget):
    month = datetime.now(IST).strftime("%Y-%m")
    with closing(connect()) as conn:
        rows = [dict(r) for r in conn.execute(
            "SELECT * FROM expenses WHERE day LIKE ? ORDER BY id DESC", (month + "%",))]
        repeats = [dict(r) for r in conn.execute(
            """SELECT MIN(item) item, amount, COUNT(*) times FROM expenses
               WHERE day LIKE ? GROUP BY LOWER(item), amount HAVING COUNT(*) > 1""",
            (month + "%",))]
    categories = {}
    for r in rows:
        categories[r["category"]] = categories.get(r["category"], 0) + r["amount"]
    spent = sum(categories.values())
    return {"budget": budget, "spent": spent, "left": budget - spent,
            "categories": categories, "repeats": repeats, "expenses": rows}
