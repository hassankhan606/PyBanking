"""modules/loans.py — Loan tracker + EMI calculator with amortization schedule."""

import math
from rich.console import Console
from rich.table   import Table
from rich.panel   import Panel
from rich         import box
from core.database import fetchall, execute

con = Console()

def calc_emi(principal: float, annual_rate: float, months: int) -> dict:
    r = annual_rate / 100 / 12
    if r == 0:
        emi = principal / months
    else:
        emi = principal * r * (1+r)**months / ((1+r)**months - 1)
    total_payment  = emi * months
    total_interest = total_payment - principal
    return {
        "emi":            emi,
        "total_payment":  total_payment,
        "total_interest": total_interest,
    }

def amortization_schedule(principal: float, annual_rate: float, months: int):
    r    = annual_rate / 100 / 12
    emi  = calc_emi(principal, annual_rate, months)["emi"]
    bal  = principal
    rows = []
    for i in range(1, months + 1):
        interest   = bal * r if r else 0
        principal_ = emi - interest
        bal       -= principal_
        rows.append({
            "month":     i,
            "emi":       emi,
            "principal": principal_,
            "interest":  interest,
            "balance":   max(bal, 0),
        })
    return rows

class LoanManager:

    def add_interactive(self) -> str:
        name = con.input("[cyan]Loan name/label:[/cyan] ").strip()
        if not name: return "Name required."
        try:
            principal = float(con.input("[cyan]Principal amount:[/cyan] ").strip())
            rate      = float(con.input("[cyan]Annual interest rate (%):[/cyan] ").strip())
            months    = int(con.input("[cyan]Tenure in months:[/cyan] ").strip())
        except ValueError:
            return "Invalid number entered."
        note = con.input("[cyan]Note (optional):[/cyan] ").strip()
        execute(
            "INSERT INTO loans (name,principal,rate,months,note) VALUES (?,?,?,?,?)",
            (name, principal, rate, months, note))
        info = calc_emi(principal, rate, months)
        return (f"✅  Loan '{name}' saved.\n"
                f"   EMI: ${info['emi']:,.2f}/month  |  "
                f"Total Interest: ${info['total_interest']:,.2f}  |  "
                f"Total Payment: ${info['total_payment']:,.2f}")

    def table(self):
        rows = fetchall("SELECT * FROM loans ORDER BY id")
        t = Table(title="Loans", box=box.ROUNDED, border_style="red",
                  header_style="bold red")
        t.add_column("ID",        style="dim",  justify="right")
        t.add_column("Name",      style="bold white")
        t.add_column("Principal", justify="right", style="cyan")
        t.add_column("Rate %",    justify="right")
        t.add_column("Months",    justify="right")
        t.add_column("EMI/mo",    justify="right", style="bold yellow")
        t.add_column("Total Int", justify="right", style="red")
        t.add_column("Total Pay", justify="right", style="bold")
        t.add_column("Note",      style="dim")
        for r in rows:
            info = calc_emi(r["principal"], r["rate"], r["months"])
            t.add_row(
                str(r["id"]), r["name"],
                f"{r['principal']:,.2f}", f"{r['rate']}",
                str(r["months"]),
                f"{info['emi']:,.2f}",
                f"{info['total_interest']:,.2f}",
                f"{info['total_payment']:,.2f}",
                r["note"] or "")
        return t

    def emi_interactive(self):
        """Interactive EMI calculator with full amortization table."""
        con.print("\n[bold cyan]── EMI Calculator ──[/bold cyan]")
        try:
            principal = float(con.input("[cyan]Principal amount:[/cyan] ").strip())
            rate      = float(con.input("[cyan]Annual interest rate (%):[/cyan] ").strip())
            months    = int(con.input("[cyan]Tenure in months:[/cyan] ").strip())
        except ValueError:
            return "[red]Invalid input.[/red]"

        info  = calc_emi(principal, rate, months)
        sched = amortization_schedule(principal, rate, months)

        # summary panel
        summary = (
            f"  Principal  : [cyan]${principal:>12,.2f}[/cyan]\n"
            f"  Rate       : [cyan]{rate}% per annum[/cyan]\n"
            f"  Tenure     : [cyan]{months} months ({months//12}y {months%12}m)[/cyan]\n"
            f"  Monthly EMI: [bold yellow]${info['emi']:>12,.2f}[/bold yellow]\n"
            f"  Total Int  : [red]${info['total_interest']:>12,.2f}[/red]\n"
            f"  Total Pay  : [bold]${info['total_payment']:>12,.2f}[/bold]"
        )
        con.print(Panel(summary, title="[bold yellow]EMI Summary[/bold yellow]",
                        border_style="yellow"))

        # amortization schedule (first 12 + last 3)
        show = con.input("\n[cyan]Show amortization schedule? (y/n):[/cyan] ").strip().lower()
        if show == "y":
            t = Table(title="Amortization Schedule", box=box.SIMPLE,
                      header_style="bold cyan", border_style="dim")
            t.add_column("Month",     justify="right", style="dim")
            t.add_column("EMI",       justify="right")
            t.add_column("Principal", justify="right", style="green")
            t.add_column("Interest",  justify="right", style="red")
            t.add_column("Balance",   justify="right", style="cyan")
            display = sched[:12] + (sched[-3:] if months > 15 else [])
            shown_months = set()
            for row in display:
                if row["month"] in shown_months: continue
                shown_months.add(row["month"])
                if row["month"] == sched[11]["month"] + 1 and months > 15:
                    t.add_row("...", "...", "...", "...", "...")
                t.add_row(str(row["month"]),
                          f"{row['emi']:,.2f}",
                          f"{row['principal']:,.2f}",
                          f"{row['interest']:,.2f}",
                          f"{row['balance']:,.2f}")
            con.print(t)
        return ""
