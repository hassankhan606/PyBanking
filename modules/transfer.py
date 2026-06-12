"""modules/transfer.py — Transfer money between accounts."""

import datetime
from rich.console import Console
from rich.table   import Table
from rich         import box
from core.database import fetchall, execute
from modules.accounts import AccountManager

con = Console()

class TransferManager:
    def __init__(self):
        self.acc = AccountManager()

    def transfer_interactive(self) -> str:
        accounts = self.acc.list_all()
        if len(accounts) < 2:
            return "You need at least 2 accounts to transfer."
        con.print("  Accounts: " + ", ".join(a["name"] for a in accounts))
        from_name = con.input("[cyan]From account:[/cyan] ").strip()
        to_name   = con.input("[cyan]To account:[/cyan] ").strip()
        src = self.acc.get(from_name)
        dst = self.acc.get(to_name)
        if not src: return f"Account '{from_name}' not found."
        if not dst: return f"Account '{to_name}' not found."
        if src["id"] == dst["id"]: return "Cannot transfer to same account."
        try:
            amount = float(con.input("[cyan]Amount:[/cyan] ").strip())
        except ValueError:
            return "Invalid amount."
        if amount <= 0:       return "Amount must be positive."
        if src["balance"] < amount:
            return f"Insufficient funds in '{from_name}'. Balance: {src['balance']:,.2f}"
        note = con.input("[cyan]Note (optional):[/cyan] ").strip()
        # debit source
        execute("INSERT INTO transactions (account_id,type,category,amount,description) VALUES (?,?,?,?,?)",
                (src["id"], "debit", "Transfer", amount, f"Transfer → {to_name}"))
        # credit dest
        execute("INSERT INTO transactions (account_id,type,category,amount,description) VALUES (?,?,?,?,?)",
                (dst["id"], "credit", "Transfer", amount, f"Transfer ← {from_name}"))
        # log transfer
        execute("INSERT INTO transfers (from_account,to_account,amount,note) VALUES (?,?,?,?)",
                (src["id"], dst["id"], amount, note))
        self.acc.update_balance(src["id"], -amount)
        self.acc.update_balance(dst["id"],  amount)
        return f"✅  {amount:,.2f} transferred from '{from_name}' → '{to_name}'."

    def history_table(self):
        rows = fetchall(
            "SELECT tr.*, a1.name as from_name, a2.name as to_name "
            "FROM transfers tr "
            "JOIN accounts a1 ON tr.from_account=a1.id "
            "JOIN accounts a2 ON tr.to_account=a2.id "
            "ORDER BY tr.date DESC LIMIT 50")
        t = Table(title="Transfer History", box=box.SIMPLE, border_style="cyan",
                  header_style="bold cyan")
        t.add_column("ID",   style="dim", justify="right")
        t.add_column("Date", style="dim")
        t.add_column("From", style="red")
        t.add_column("To",   style="green")
        t.add_column("Amount", justify="right", style="bold cyan")
        t.add_column("Note", style="dim")
        for r in rows:
            t.add_row(str(r["id"]), r["date"][:16], r["from_name"],
                      r["to_name"], f"{r['amount']:,.2f}", r["note"] or "")
        return t
