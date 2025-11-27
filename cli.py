# cli.py
import argparse
from models import add_expense, list_expenses, delete_expense, monthly_summary, export_csv, get_expense, set_setting, get_monthly_budget
from utils import parse_date, format_row, fmt_currency
from datetime import datetime
import sys

def cmd_add(args):
    try:
        date_iso = parse_date(args.date)
    except ValueError as e:
        print("Error:", e)
        return
    expense_id = add_expense(float(args.amount), args.category, args.description, date_iso)
    print(f"Added expense id={expense_id}: {date_iso} | {args.category} | {fmt_currency(float(args.amount))}")
    # check budget
    budget = get_monthly_budget()
    if budget:
        yr, m, _ = date_iso.split("-")
        summary = monthly_summary(int(yr), int(m))
        if summary["total"] > budget:
            print(f"⚠️  Monthly budget exceeded! spent {fmt_currency(summary['total'])} / budget {fmt_currency(budget)}")

def cmd_list(args):
    rows = list_expenses(limit=args.limit)
    if not rows:
        print("No expenses yet.")
        return
    for r in rows:
        print(format_row(r))

def cmd_delete(args):
    n = delete_expense(args.id)
    if n:
        print(f"Deleted expense id={args.id}")
    else:
        print(f"Expense id={args.id} not found.")

def cmd_month(args):
    y = args.year or datetime.now().year
    m = args.month or datetime.now().month
    summary = monthly_summary(int(y), int(m))
    print(f"Summary for {y}-{m:02d}")
    print("Total spent:", fmt_currency(summary["total"]))
    print("By category:")
    for cat, amt in summary["by_category"].items():
        print(f"  {cat:12} {fmt_currency(amt)}")
    if args.export:
        path = export_csv(args.export, summary["items"])
        print("Exported to", path)

def cmd_budget_set(args):
    try:
        b = float(args.amount)
        set_setting("monthly_budget", str(b))
        print(f"Monthly budget set to {fmt_currency(b)}")
    except ValueError:
        print("Invalid budget amount")

def main():
    parser = argparse.ArgumentParser(prog="expense", description="Personal Expense Tracker")
    sub = parser.add_subparsers(dest="command")

    # add
    p = sub.add_parser("add", help="Add a new expense")
    p.add_argument("amount", help="Amount spent (e.g. 19.99)")
    p.add_argument("category", help="Category (food, travel, bills...)")
    p.add_argument("-d", "--date", help="Date (YYYY-MM-DD or DD/MM/YYYY). Default today", default=None)
    p.add_argument("-m", "--description", help="Short description", default="")
    p.set_defaults(func=cmd_add)

    # list
    p = sub.add_parser("list", help="List recent expenses")
    p.add_argument("-n", "--limit", type=int, help="Limit items", default=50)
    p.set_defaults(func=cmd_list)

    # delete
    p = sub.add_parser("delete", help="Delete an expense by id")
    p.add_argument("id", type=int, help="Expense id")
    p.set_defaults(func=cmd_delete)

    # monthly summary
    p = sub.add_parser("month", help="Monthly summary")
    p.add_argument("--year", type=int, help="Year (defaults current)")
    p.add_argument("--month", type=int, help="Month number (1-12; default current)")
    p.add_argument("--export", help="Export CSV path (optional)", default=None)
    p.set_defaults(func=cmd_month)

    # budget
    p = sub.add_parser("budget", help="Set or show budget")
    psub = p.add_subparsers(dest="subcmd")
    ps = psub.add_parser("set", help="Set monthly budget")
    ps.add_argument("amount", help="Budget amount (e.g. 500.00)")
    ps.set_defaults(func=cmd_budget_set)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        return
    args.func(args)

if __name__ == "__main__":
    main()
