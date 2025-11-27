# utils.py
from datetime import datetime, date
from typing import Optional

def parse_date(text: str) -> str:
    """
    Accepts:
      - empty string or None -> today
      - YYYY-MM-DD
      - DD/MM/YYYY
    Returns ISO date string YYYY-MM-DD
    """
    if not text:
        return date.today().isoformat()
    text = text.strip()
    try:
        # try ISO first
        dt = datetime.strptime(text, "%Y-%m-%d")
        return dt.date().isoformat()
    except ValueError:
        pass
    try:
        dt = datetime.strptime(text, "%d/%m/%Y")
        return dt.date().isoformat()
    except ValueError:
        raise ValueError("Date must be YYYY-MM-DD or DD/MM/YYYY")

def fmt_currency(amount: float) -> str:
    return f"{amount:.2f}"

def format_row(row) -> str:
    return f"[{row['id']}] {row['date']} | {row['category']:12} | {fmt_currency(row['amount']):>8} | {row['description'] or ''}"
