"""core/app.py — Main terminal UI and command dispatcher."""

import datetime
from rich.console import Console
from rich.panel   import Panel
from rich.table   import Table
from rich.columns import Columns
from rich.text    import Text
from rich         import box

from core.database import init_db
from modules.accounts    import AccountManager
from modules.transactions import TransactionManager
from modules.transfer    import TransferManager
from modules.portfolio   import PortfolioManager
from modules.loans       import LoanManager
from modules.budgets     import BudgetManager
from modules.rates       import RatesManager
from modules.exporter    import Exporter
from charts.chart_engine import ChartEngine

con = Console()

BANNER = """[bold cyan]
  ██████╗ ██╗   ██╗      ██████╗  █████╗ ███╗   ██╗██╗  ██╗
  ██╔══██╗╚██╗ ██╔╝      ██╔══██╗██╔══██╗████╗  ██║██║ ██╔╝
  ██████╔╝ ╚████╔╝ █████╗██████╔╝███████║██╔██╗ ██║█████╔╝ 
  ██╔═══╝   ╚██╔╝  ╚════╝██╔══██╗██╔══██║██║╚██╗██║██╔═██╗ 
  ██║        ██║         ██████╔╝██║  ██║██║ ╚████║██║  ██╗
  ╚═╝        ╚═╝         ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝
[/bold cyan][dim]  Personal Digital Bank  •  Finance Tracker  •  Portfolio Manager[/dim]"""

MENU = [
    ("ACCOUNTS",    [
        ("acc list",         "List all accounts / wallets"),
        ("acc new",          "Create a new account"),
        ("acc delete <name>","Delete an account"),
        ("acc rename",       "Rename an account"),
    ]),
    ("TRANSACTIONS", [
        ("deposit",          "Add money to an account"),
        ("withdraw",         "Withdraw money"),
        ("history [acc]",    "View transaction history"),
        ("summary",          "Monthly income vs expense"),
    ]),
    ("TRANSFERS", [
        ("transfer",         "Move money between accounts"),
        ("thistory",         "Transfer history"),
    ]),
    ("PORTFOLIO", [
        ("port add",         "Add stock / crypto holding"),
        ("port list",        "View portfolio + live P&L"),
        ("port remove <id>", "Remove a holding"),
        ("port value",       "Total portfolio value"),
    ]),
    ("LOANS & EMI", [
        ("loan add",         "Add a loan"),
        ("loan list",        "View all loans"),
        ("emi",              "Calculate EMI for any loan"),
    ]),
    ("BUDGETS", [
        ("budget set",       "Set monthly category budget"),
        ("budget status",    "Budget usage this month"),
    ]),
    ("LIVE RATES", [
        ("rates",            "Live forex exchange rates"),
        ("crypto",           "Live top crypto prices"),
        ("convert",          "Currency converter"),
        ("stocks <sym>",     "Live stock quote"),
    ]),
    ("CHARTS", [
        ("chart balance",    "Balance per account bar chart"),
        ("chart spending",   "Spending by category pie chart"),
        ("chart history",    "Income vs expense line chart"),
        ("chart portfolio",  "Portfolio allocation pie chart"),
        ("chart net",        "Net worth over time"),
    ]),
    ("EXPORT", [
        ("export csv",       "Export all transactions to CSV"),
        ("export json",      "Export full data to JSON"),
        ("export summary",   "Export monthly summary"),
    ]),
]


class App:
    def __init__(self):
        init_db()
        self.acc   = AccountManager()
        self.tx    = TransactionManager()
        self.tr    = TransferManager()
        self.port  = PortfolioManager()
        self.loan  = LoanManager()
        self.bud   = BudgetManager()
        self.rates = RatesManager()
        self.exp   = Exporter()
        self.chart = ChartEngine()
        self.running = True

    # ── display ──────────────────────────────────────────
    def _banner(self):
        con.print(Panel(BANNER, border_style="cyan", expand=False))
        now = datetime.datetime.now().strftime("%A, %B %d %Y  •  %I:%M %p")
        con.print(f"  [dim]{now}[/dim]\n")

    def _dashboard(self):
        """Quick summary panel shown at startup."""
        accounts = self.acc.list_all()
        total    = sum(a["balance"] for a in accounts)

        # accounts table
        t = Table(box=box.SIMPLE, border_style="cyan", show_header=True,
                  header_style="bold cyan", expand=False)
        t.add_column("Account",  style="bold white")
        t.add_column("Type",     style="dim")
        t.add_column("Currency", style="dim")
        t.add_column("Balance",  style="bold green", justify="right")
        for a in accounts:
            t.add_row(a["name"], a["type"].title(), a["currency"],
                      f"{a['balance']:,.2f}")
        if accounts:
            t.add_section()
            t.add_row("[bold]TOTAL[/bold]", "", "", f"[bold cyan]{total:,.2f}[/bold cyan]")

        con.print(Panel(t, title="[bold cyan]💳  Dashboard[/bold cyan]",
                        border_style="cyan"))

    def _show_menu(self):
        cols = []
        for section, cmds in MENU:
            t = Table(box=box.SIMPLE, show_header=False, padding=(0,1))
            t.add_column(style="bold cyan")
            t.add_column(style="dim")
            t.add_row(f"[bold yellow]{section}[/bold yellow]", "")
            for cmd, desc in cmds:
                t.add_row(f"  {cmd}", desc)
            cols.append(t)
        con.print(Columns(cols, equal=False, expand=False))

    def _say(self, msg, style="bold green"):
        con.print(f"\n[{style}]✦  {msg}[/{style}]\n")

    def _err(self, msg):
        con.print(f"\n[bold red]✘  {msg}[/bold red]\n")

    def _prompt(self):
        now = datetime.datetime.now().strftime("%H:%M")
        return con.input(f"[dim]{now}[/dim] [bold cyan]bank ▸[/bold cyan] ").strip()

    # ── dispatcher ───────────────────────────────────────
    def _handle(self, raw: str):
        parts = raw.strip().split(maxsplit=2)
        if not parts:
            return
        kw  = parts[0].lower()
        sub = parts[1].lower() if len(parts) > 1 else ""
        arg = parts[2] if len(parts) > 2 else ""

        # ── accounts ─────────────────────────────────────
        if kw == "acc":
            if sub == "list":   con.print(self.acc.table())
            elif sub == "new":  self._say(self.acc.create_interactive())
            elif sub == "delete": self._say(self.acc.delete(arg or sub))
            elif sub == "rename": self._say(self.acc.rename_interactive())
            else: self._err("acc list | acc new | acc delete <name> | acc rename")

        # ── transactions ─────────────────────────────────
        elif kw == "deposit":
            self._say(self.tx.deposit_interactive())
        elif kw == "withdraw":
            self._say(self.tx.withdraw_interactive())
        elif kw == "history":
            con.print(self.tx.history_table(sub or arg or None))
        elif kw == "summary":
            con.print(self.tx.monthly_summary())

        # ── transfers ────────────────────────────────────
        elif kw == "transfer":
            self._say(self.tr.transfer_interactive())
        elif kw == "thistory":
            con.print(self.tr.history_table())

        # ── portfolio ────────────────────────────────────
        elif kw == "port":
            if sub == "add":       self._say(self.port.add_interactive())
            elif sub == "list":    con.print(self.port.table())
            elif sub == "remove":  self._say(self.port.remove(arg))
            elif sub == "value":   self._say(self.port.total_value())
            else: self._err("port add | port list | port remove <id> | port value")

        # ── loans ─────────────────────────────────────────
        elif kw == "loan":
            if sub == "add":   self._say(self.loan.add_interactive())
            elif sub == "list": con.print(self.loan.table())
            else: self._err("loan add | loan list")
        elif kw == "emi":
            con.print(self.loan.emi_interactive())

        # ── budgets ──────────────────────────────────────
        elif kw == "budget":
            if sub == "set":    self._say(self.bud.set_interactive())
            elif sub == "status": con.print(self.bud.status_table())
            else: self._err("budget set | budget status")

        # ── live rates ───────────────────────────────────
        elif kw == "rates":   con.print(self.rates.forex_table())
        elif kw == "crypto":  con.print(self.rates.crypto_table())
        elif kw == "convert": self._say(self.rates.convert_interactive())
        elif kw == "stocks":  con.print(self.rates.stock_quote(sub or arg))

        # ── charts ───────────────────────────────────────
        elif kw == "chart":
            if   sub == "balance":   self.chart.balance_bar()
            elif sub == "spending":  self.chart.spending_pie()
            elif sub == "history":   self.chart.income_expense_line()
            elif sub == "portfolio": self.chart.portfolio_pie()
            elif sub == "net":       self.chart.net_worth_line()
            else: self._err("chart balance | spending | history | portfolio | net")

        # ── export ───────────────────────────────────────
        elif kw == "export":
            if   sub == "csv":     self._say(self.exp.to_csv())
            elif sub == "json":    self._say(self.exp.to_json())
            elif sub == "summary": self._say(self.exp.monthly_summary_csv())
            else: self._err("export csv | json | summary")

        # ── help / menu ──────────────────────────────────
        elif kw in ("help", "?", "menu"):
            self._show_menu()

        elif kw == "dashboard":
            self._dashboard()

        elif kw in ("quit", "exit", "bye"):
            self._say("Goodbye. Your data is saved. 💾")
            self.running = False

        elif raw.strip() == "":
            pass
        else:
            self._err(f"Unknown command '{raw}'. Type 'help' for the menu.")

    # ── main loop ─────────────────────────────────────────
    def start(self):
        self._banner()
        self._dashboard()
        self._show_menu()
        while self.running:
            try:
                raw = self._prompt()
                self._handle(raw)
            except KeyboardInterrupt:
                self._say("Use 'quit' to exit safely.")
            except Exception:
                con.print_exception()
