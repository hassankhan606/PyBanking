"""modules/budgets.py — Monthly category budgets with usage tracking."""

import datetime
from rich.console import Console
from rich.table   import Table
from rich.progress import Progress, BarColumn, TextColumn
from rich         import box
from core.database import fetchall, fetchone, execute

con = Console()

class BudgetManager:

    def set_interactive(self) -> str:
        CATS = ["Food","Transport","Shopping","Bills","Health","Entertainment","Other"]
        con.print("  Categories: " + ", ".join(CATS))
        cat = con.input("[cyan]Category:[/cyan] ").strip().title()
        if not cat: return "Category required."
        try:
            limit = float(con.input("[cyan]Monthly limit ($):[/cyan] ").strip())
        except ValueError:
            return "Invalid amount."
        existing = fetchone("SELECT id FROM budgets WHERE LOWER(category)=LOWER(?)", (cat,))
        if existing:
            execute("UPDATE budgets SET monthly=? WHERE LOWER(category)=LOWER(?)", (limit, cat))
            return f"Budget for '{cat}' updated to ${limit:,.2f}/month."
        else:
            execute("INSERT INTO budgets (category,monthly) VALUES (?,?)", (cat, limit))
            return f"Budget set: '{cat}' = ${limit:,.2f}/month."

    def status_table(self):
        month   = datetime.date.today().strftime("%Y-%m")
        budgets = fetchall("SELECT * FROM budgets ORDER BY category")
        if not budgets:
            return "[yellow]No budgets set. Use 'budget set' to create one.[/yellow]"

        t = Table(title=f"Budget Status — {month}", box=box.ROUNDED,
                  border_style="yellow", header_style="bold yellow")
        t.add_column("Category", style="bold white")
        t.add_column("Budget",   justify="right", style="cyan")
        t.add_column("Spent",    justify="right", style="bold")
        t.add_column("Left",     justify="right")
        t.add_column("Usage",    style="bold")
        t.add_column("Status",   style="bold")

        for b in budgets:
            spent_row = fetchone(
                "SELECT COALESCE(SUM(amount),0) as total FROM transactions "
                "WHERE type='debit' AND LOWER(category)=LOWER(?) AND date LIKE ?",
                (b["category"], f"{month}%"))
            spent = spent_row["total"] if spent_row else 0
            left  = b["monthly"] - spent
            pct   = min(spent / b["monthly"] * 100, 100) if b["monthly"] else 0

            # colour thresholds
            if pct >= 100:
                color, status = "bold red",    "🔴 OVER"
            elif pct >= 80:
                color, status = "bold yellow", "🟡 HIGH"
            elif pct >= 50:
                color, status = "cyan",        "🔵 MID"
            else:
                color, status = "green",       "🟢 OK"

            bar_filled = int(pct / 5)
            bar = "█" * bar_filled + "░" * (20 - bar_filled)

            t.add_row(b["category"],
                      f"${b['monthly']:,.2f}",
                      f"[{color}]${spent:,.2f}[/{color}]",
                      f"[{'red' if left<0 else 'green'}]${left:,.2f}[/{'red' if left<0 else 'green'}]",
                      f"[{color}]{bar} {pct:.0f}%[/{color}]",
                      status)
        return t
