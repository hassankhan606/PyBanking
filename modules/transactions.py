"""modules/transactions.py — Deposits, withdrawals, history, summary."""

import datetime
from rich.console import Console
from rich.table   import Table
from rich         import box
from core.database import fetchall, fetchone, execute
from modules.accounts import AccountManager

con = Console()
CATEGORIES = ["Food","Transport","Shopping","Bills","Health","Entertainment",
              "Salary","Investment","Transfer","General","Other"]

class TransactionManager:
    def __init__(self):
        self.acc = AccountManager()

    def _pick_account(self, prompt="Account name: ") -> dict | None:
        accounts = self.acc.list_all()
        if not accounts:
            con.print("[red]No accounts found. Create one first with 'acc new'.[/red]")
            return None
        con.print("  Accounts: " + ", ".join(a["name"] for a in accounts))
        name = con.input(f"[cyan]{prompt}[/cyan] ").strip()
        acc  = self.acc.get(name)
        if not acc:
            con.print(f"[red]Account '{name}' not found.[/red]")
        return acc

    def deposit_interactive(self) -> str:
        acc = self._pick_account("Deposit to account: ")
        if not acc: return "Deposit cancelled."
        try:
            amount = float(con.input("[cyan]Amount:[/cyan] ").strip())
            if amount <= 0: return "Amount must be positive."
        except ValueError:
            return "Invalid amount."
        con.print("  Categories: " + ", ".join(CATEGORIES))
        cat  = con.input("[cyan]Category (default: General):[/cyan] ").strip() or "General"
        desc = con.input("[cyan]Description:[/cyan] ").strip() or "Deposit"
        date = con.input("[cyan]Date (YYYY-MM-DD, blank=today):[/cyan] ").strip()
        if not date:
            date = datetime.date.today().isoformat()
        execute("INSERT INTO transactions (account_id,type,category,amount,description,date) VALUES (?,?,?,?,?,?)",
                (acc["id"], "credit", cat, amount, desc, date))
        self.acc.update_balance(acc["id"], amount)
        new_bal = fetchone("SELECT balance FROM accounts WHERE id=?", (acc["id"],))["balance"]
        return f"✅  +{amount:,.2f} deposited to '{acc['name']}'. New balance: {new_bal:,.2f}"

    def withdraw_interactive(self) -> str:
        acc = self._pick_account("Withdraw from account: ")
        if not acc: return "Withdrawal cancelled."
        try:
            amount = float(con.input("[cyan]Amount:[/cyan] ").strip())
            if amount <= 0: return "Amount must be positive."
        except ValueError:
            return "Invalid amount."
        if acc["balance"] < amount:
            return f"❌  Insufficient funds. Balance: {acc['balance']:,.2f}"
        con.print("  Categories: " + ", ".join(CATEGORIES))
        cat  = con.input("[cyan]Category (default: General):[/cyan] ").strip() or "General"
        desc = con.input("[cyan]Description:[/cyan] ").strip() or "Withdrawal"
        date = con.input("[cyan]Date (YYYY-MM-DD, blank=today):[/cyan] ").strip()
        if not date:
            date = datetime.date.today().isoformat()
        execute("INSERT INTO transactions (account_id,type,category,amount,description,date) VALUES (?,?,?,?,?,?)",
                (acc["id"], "debit", cat, amount, desc, date))
        self.acc.update_balance(acc["id"], -amount)
        new_bal = fetchone("SELECT balance FROM accounts WHERE id=?", (acc["id"],))["balance"]
        return f"✅  -{amount:,.2f} withdrawn from '{acc['name']}'. New balance: {new_bal:,.2f}"

    def history_table(self, account_name=None):
        if account_name:
            acc = self.acc.get(account_name)
            if not acc:
                return f"[red]Account '{account_name}' not found.[/red]"
            rows = fetchall(
                "SELECT t.*, a.name as acc_name FROM transactions t "
                "JOIN accounts a ON t.account_id=a.id "
                "WHERE t.account_id=? ORDER BY t.date DESC, t.id DESC LIMIT 50",
                (acc["id"],))
            title = f"Transactions — {account_name}"
        else:
            rows = fetchall(
                "SELECT t.*, a.name as acc_name FROM transactions t "
                "JOIN accounts a ON t.account_id=a.id "
                "ORDER BY t.date DESC, t.id DESC LIMIT 100")
            title = "All Transactions (last 100)"

        t = Table(title=title, box=box.SIMPLE, border_style="cyan",
                  header_style="bold cyan")
        t.add_column("ID",      style="dim",        justify="right")
        t.add_column("Date",    style="dim")
        t.add_column("Account", style="white")
        t.add_column("Type",    style="bold")
        t.add_column("Category",style="cyan")
        t.add_column("Desc",    style="dim")
        t.add_column("Amount",  justify="right", style="bold")
        for r in rows:
            color  = "green" if r["type"] == "credit" else "red"
            sign   = "+" if r["type"] == "credit" else "-"
            t.add_row(str(r["id"]), r["date"], r["acc_name"],
                      f"[{color}]{r['type'].upper()}[/{color}]",
                      r["category"], r["description"] or "",
                      f"[{color}]{sign}{r['amount']:,.2f}[/{color}]")
        return t

    def monthly_summary(self):
        month = datetime.date.today().strftime("%Y-%m")
        rows  = fetchall(
            "SELECT type, category, SUM(amount) as total "
            "FROM transactions WHERE date LIKE ? "
            "GROUP BY type, category ORDER BY total DESC",
            (f"{month}%",))
        t = Table(title=f"Monthly Summary — {month}", box=box.ROUNDED,
                  border_style="yellow", header_style="bold yellow")
        t.add_column("Type",     style="bold")
        t.add_column("Category", style="cyan")
        t.add_column("Total",    justify="right", style="bold")
        income = expense = 0
        for r in rows:
            c = "green" if r["type"]=="credit" else "red"
            t.add_row(f"[{c}]{r['type'].upper()}[/{c}]",
                      r["category"], f"[{c}]{r['total']:,.2f}[/{c}]")
            if r["type"] == "credit":  income  += r["total"]
            else:                      expense += r["total"]
        t.add_section()
        t.add_row("[green]INCOME[/green]",  "", f"[green]+{income:,.2f}[/green]")
        t.add_row("[red]EXPENSE[/red]",     "", f"[red]-{expense:,.2f}[/red]")
        net_c = "green" if income >= expense else "red"
        t.add_row("[bold]NET[/bold]",        "", f"[bold {net_c}]{income-expense:,.2f}[/bold {net_c}]")
        return t

    def get_monthly_data(self):
        """Returns list of (month, income, expense) for chart."""
        rows = fetchall(
            "SELECT strftime('%Y-%m', date) as month, type, SUM(amount) as total "
            "FROM transactions GROUP BY month, type ORDER BY month")
        data = {}
        for r in rows:
            m = r["month"]
            if m not in data:
                data[m] = {"income": 0, "expense": 0}
            if r["type"] == "credit":  data[m]["income"]  += r["total"]
            else:                      data[m]["expense"] += r["total"]
        return data

    def get_spending_by_category(self):
        month = datetime.date.today().strftime("%Y-%m")
        return fetchall(
            "SELECT category, SUM(amount) as total FROM transactions "
            "WHERE type='debit' AND date LIKE ? GROUP BY category ORDER BY total DESC",
            (f"{month}%",))
