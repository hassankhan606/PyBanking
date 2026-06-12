"""modules/accounts.py — Create, list, delete, rename accounts/wallets."""

from rich.console import Console
from rich.table   import Table
from rich         import box
from core.database import fetchall, fetchone, execute

con = Console()
TYPES    = ["checking", "savings", "wallet", "investment", "cash"]
COLORS   = ["#00bcd4","#4caf50","#ff9800","#9c27b0","#f44336","#2196f3"]

class AccountManager:

    def list_all(self):
        return fetchall("SELECT * FROM accounts ORDER BY id")

    def get(self, name):
        return fetchone("SELECT * FROM accounts WHERE LOWER(name)=LOWER(?)", (name,))

    def table(self):
        rows = self.list_all()
        t = Table(title="Accounts & Wallets", box=box.ROUNDED,
                  border_style="cyan", header_style="bold cyan")
        t.add_column("ID",       style="dim",       justify="right")
        t.add_column("Name",     style="bold white")
        t.add_column("Type",     style="cyan")
        t.add_column("Currency", style="dim")
        t.add_column("Balance",  style="bold green", justify="right")
        t.add_column("Created",  style="dim")
        total = 0
        for a in rows:
            t.add_row(str(a["id"]), a["name"], a["type"].title(),
                      a["currency"], f"{a['balance']:,.2f}", a["created"][:10])
            total += a["balance"]
        if rows:
            t.add_section()
            t.add_row("", "[bold]TOTAL[/bold]", "", "", f"[bold cyan]{total:,.2f}[/bold cyan]", "")
        return t

    def create_interactive(self) -> str:
        name = con.input("[cyan]Account name:[/cyan] ").strip()
        if not name:
            return "Name cannot be empty."
        if self.get(name):
            return f"Account '{name}' already exists."
        con.print("Types: " + ", ".join(TYPES))
        atype = con.input("[cyan]Type (default: checking):[/cyan] ").strip() or "checking"
        if atype not in TYPES:
            atype = "checking"
        currency = (con.input("[cyan]Currency (default: USD):[/cyan] ").strip() or "USD").upper()
        balance  = 0.0
        b = con.input("[cyan]Opening balance (default 0):[/cyan] ").strip()
        try:    balance = float(b)
        except: balance = 0.0
        execute("INSERT INTO accounts (name,type,currency,balance) VALUES (?,?,?,?)",
                (name, atype, currency, balance))
        return f"Account '{name}' ({atype}, {currency}) created with balance {balance:,.2f}."

    def delete(self, name: str) -> str:
        acc = self.get(name)
        if not acc:
            return f"Account '{name}' not found."
        confirm = con.input(f"[red]Delete '{name}'? This removes all its transactions. (yes/no):[/red] ")
        if confirm.lower() != "yes":
            return "Cancelled."
        execute("DELETE FROM transactions WHERE account_id=?", (acc["id"],))
        execute("DELETE FROM accounts WHERE id=?", (acc["id"],))
        return f"Account '{name}' deleted."

    def rename_interactive(self) -> str:
        old = con.input("[cyan]Current account name:[/cyan] ").strip()
        acc = self.get(old)
        if not acc:
            return f"Account '{old}' not found."
        new = con.input("[cyan]New name:[/cyan] ").strip()
        if not new:
            return "Name cannot be empty."
        execute("UPDATE accounts SET name=? WHERE id=?", (new, acc["id"]))
        return f"Renamed '{old}' → '{new}'."

    def update_balance(self, account_id: int, delta: float):
        execute("UPDATE accounts SET balance = balance + ? WHERE id=?", (delta, account_id))
