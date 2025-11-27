# models.py
from db import get_connection
from datetime import datetime
from collections import defaultdict
import csv
from pathlib import Path

def add_expense(amount: float, category: str, description: str, date_str: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO expenses (amount, category, description, date) VALUES (?,?,?,?)",
        (amount, category, description, date_str)
    )
    conn.commit()
    conn.close()
    return cur.lastrowid

def list_expenses(limit=None, offset=0):
    conn = get_connection()
    cur = conn.cursor()
    q = "SELECT * FROM expenses ORDER BY date DESC, id DESC"
    if limit:
        q += f" LIMIT {limit} OFFSET {offset}"
    cur.execute(q)
    rows = cur.fetchall()
    conn.close()
    return rows

def get_expense(expense_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,))
    row = cur.fetchone()
    conn.close()
    return row

def delete_expense(expense_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    affected = cur.rowcount
    conn.commit()
    conn.close()
    return affected

def expenses_between(start_date, end_date):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM expenses WHERE date BETWEEN ? AND ? ORDER BY date ASC",
        (start_date, end_date)
    )
    rows = cur.fetchall()
    conn.close()
    return rows

def monthly_summary(year: int, month: int):
    start = f"{year:04d}-{month:02d}-01"
    if month == 12:
        end = f"{year+1:04d}-01-01"
    else:
        end = f"{year:04d}-{month+1:02d}-01"
    rows = expenses_between(start, end)
    total = sum(row["amount"] for row in rows)
    by_category = defaultdict(float)
    for r in rows:
        by_category[r["category"]] += r["amount"]
    return {"total": total, "by_category": dict(by_category), "items": rows}

def export_csv(filepath: str, rows):
    p = Path(filepath)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "amount", "category", "description", "date"])
        for r in rows:
            writer.writerow([r["id"], r["amount"], r["category"], r["description"], r["date"]])
    return str(p.resolve())

# Settings (budget)
def set_setting(key: str, value: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, value))
    conn.commit()
    conn.close()

def get_setting(key: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT value FROM settings WHERE key = ?", (key,))
    r = cur.fetchone()
    conn.close()
    return r["value"] if r else None

def get_monthly_budget():
    v = get_setting("monthly_budget")
    return float(v) if v else None
