"""charts/chart_engine.py — All matplotlib charts for PyBank."""

import os, datetime
import matplotlib
matplotlib.use("Agg")          # non-interactive backend — saves to file
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.gridspec import GridSpec
from rich.console import Console
from core.database import fetchall

con        = Console()
CHART_DIR  = os.path.join(os.path.dirname(os.path.dirname(__file__)), "exports")

# colour palette
PALETTE  = ["#00bcd4","#4caf50","#ff9800","#e91e63","#9c27b0",
            "#2196f3","#ff5722","#8bc34a","#ffc107","#607d8b"]
BG       = "#0e1117"
FG       = "#e0e0e0"
GRID_C   = "#1e2530"

def _apply_dark(ax, title="", xlabel="", ylabel=""):
    ax.set_facecolor(BG)
    ax.figure.patch.set_facecolor(BG)
    ax.tick_params(colors=FG, labelsize=9)
    ax.xaxis.label.set_color(FG)
    ax.yaxis.label.set_color(FG)
    ax.title.set_color(FG)
    for spine in ax.spines.values():
        spine.set_edgecolor(GRID_C)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.grid(color=GRID_C, linewidth=0.5, linestyle="--")
    if title:   ax.set_title(title, color=FG, fontsize=12, pad=10)
    if xlabel:  ax.set_xlabel(xlabel, color=FG)
    if ylabel:  ax.set_ylabel(ylabel, color=FG)

def _save(fig, name: str) -> str:
    os.makedirs(CHART_DIR, exist_ok=True)
    path = os.path.join(CHART_DIR, f"{name}.png")
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    return path

class ChartEngine:

    # ── 1. Balance per account bar ────────────────────────
    def balance_bar(self):
        rows = fetchall("SELECT name, balance FROM accounts ORDER BY balance DESC")
        if not rows:
            con.print("[yellow]No accounts found.[/yellow]"); return
        names   = [r["name"]    for r in rows]
        balances= [r["balance"] for r in rows]
        colors  = [PALETTE[i % len(PALETTE)] for i in range(len(names))]

        fig, ax = plt.subplots(figsize=(10, 5))
        bars = ax.bar(names, balances, color=colors, edgecolor=BG, linewidth=0.5)
        _apply_dark(ax, "Account Balances", "Account", "Balance (USD)")
        for bar, val in zip(bars, balances):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(balances)*0.01,
                    f"${val:,.0f}", ha="center", va="bottom", color=FG, fontsize=9)
        path = _save(fig, "chart_balance")
        con.print(f"[green]✅  Chart saved → {path}[/green]")
        self._try_open(path)

    # ── 2. Spending by category pie ───────────────────────
    def spending_pie(self):
        month = datetime.date.today().strftime("%Y-%m")
        rows  = fetchall(
            "SELECT category, SUM(amount) as total FROM transactions "
            "WHERE type='debit' AND date LIKE ? GROUP BY category ORDER BY total DESC",
            (f"{month}%",))
        if not rows:
            con.print("[yellow]No spending data for this month.[/yellow]"); return
        labels = [r["category"] for r in rows]
        values = [r["total"]    for r in rows]
        colors = PALETTE[:len(labels)]

        fig, ax = plt.subplots(figsize=(8, 8))
        ax.set_facecolor(BG); fig.patch.set_facecolor(BG)
        wedges, texts, autotexts = ax.pie(
            values, labels=labels, colors=colors,
            autopct="%1.1f%%", startangle=140,
            textprops={"color": FG, "fontsize": 10},
            wedgeprops={"edgecolor": BG, "linewidth": 2})
        for at in autotexts:
            at.set_color(BG); at.set_fontweight("bold")
        ax.set_title(f"Spending by Category — {month}", color=FG, fontsize=13)
        path = _save(fig, "chart_spending")
        con.print(f"[green]✅  Chart saved → {path}[/green]")
        self._try_open(path)

    # ── 3. Income vs Expense line chart ──────────────────
    def income_expense_line(self):
        rows = fetchall(
            "SELECT strftime('%Y-%m', date) as month, type, SUM(amount) as total "
            "FROM transactions GROUP BY month, type ORDER BY month")
        if not rows:
            con.print("[yellow]No transaction data.[/yellow]"); return

        data = {}
        for r in rows:
            m = r["month"]
            if m not in data: data[m] = {"income": 0, "expense": 0}
            if r["type"] == "credit": data[m]["income"]  += r["total"]
            else:                     data[m]["expense"] += r["total"]

        months  = sorted(data.keys())
        incomes = [data[m]["income"]  for m in months]
        expenses= [data[m]["expense"] for m in months]
        net     = [i - e for i, e in zip(incomes, expenses)]

        fig, ax = plt.subplots(figsize=(12, 5))
        ax.plot(months, incomes,  color="#4caf50", marker="o", linewidth=2, label="Income")
        ax.plot(months, expenses, color="#f44336", marker="o", linewidth=2, label="Expense")
        ax.fill_between(months, incomes, expenses,
                        where=[i>=e for i,e in zip(incomes,expenses)],
                        alpha=0.15, color="#4caf50", label="Net Positive")
        ax.fill_between(months, incomes, expenses,
                        where=[i<e for i,e in zip(incomes,expenses)],
                        alpha=0.15, color="#f44336", label="Net Negative")
        ax.plot(months, net, color="#ffc107", linestyle="--", linewidth=1.5, label="Net")
        _apply_dark(ax, "Income vs Expense Over Time", "Month", "Amount (USD)")
        ax.legend(facecolor=BG, labelcolor=FG, edgecolor=GRID_C)
        plt.xticks(rotation=45, ha="right")
        path = _save(fig, "chart_history")
        con.print(f"[green]✅  Chart saved → {path}[/green]")
        self._try_open(path)

    # ── 4. Portfolio allocation pie ───────────────────────
    def portfolio_pie(self):
        rows = fetchall("SELECT symbol, qty, buy_price FROM portfolio")
        if not rows:
            con.print("[yellow]No portfolio holdings.[/yellow]"); return
        # use cost basis since live fetching per symbol may be slow
        agg = {}
        for r in rows:
            val = r["qty"] * r["buy_price"]
            agg[r["symbol"]] = agg.get(r["symbol"], 0) + val
        labels = list(agg.keys())
        values = list(agg.values())
        colors = PALETTE[:len(labels)]

        fig, ax = plt.subplots(figsize=(8, 8))
        ax.set_facecolor(BG); fig.patch.set_facecolor(BG)
        wedges, texts, autotexts = ax.pie(
            values, labels=labels, colors=colors,
            autopct="%1.1f%%", startangle=140,
            textprops={"color": FG, "fontsize": 10},
            wedgeprops={"edgecolor": BG, "linewidth": 2})
        for at in autotexts:
            at.set_color(BG); at.set_fontweight("bold")
        total = sum(values)
        ax.set_title(f"Portfolio Allocation  (total cost: ${total:,.2f})", color=FG, fontsize=13)
        path = _save(fig, "chart_portfolio")
        con.print(f"[green]✅  Chart saved → {path}[/green]")
        self._try_open(path)

    # ── 5. Net worth over time ────────────────────────────
    def net_worth_line(self):
        """Reconstructs net worth per day from transaction history."""
        accounts = fetchall("SELECT id, balance FROM accounts")
        if not accounts:
            con.print("[yellow]No accounts found.[/yellow]"); return

        # get all transactions ordered by date
        txns = fetchall(
            "SELECT date, type, amount FROM transactions ORDER BY date ASC")
        if not txns:
            con.print("[yellow]No transactions yet.[/yellow]"); return

        # total current balance
        current_total = sum(a["balance"] for a in accounts)
        # walk backwards from current to reconstruct daily snapshots
        from collections import defaultdict
        daily = defaultdict(float)
        for tx in txns:
            d = tx["date"]
            if tx["type"] == "credit": daily[d] += tx["amount"]
            else:                      daily[d] -= tx["amount"]

        days    = sorted(daily.keys())
        running = 0
        points  = []
        for d in days:
            running += daily[d]
            points.append((d, running))

        dates  = [p[0] for p in points]
        values = [p[1] for p in points]

        fig, ax = plt.subplots(figsize=(12, 5))
        ax.plot(dates, values, color="#00bcd4", linewidth=2.5, marker="o", markersize=4)
        ax.fill_between(dates, values, alpha=0.15, color="#00bcd4")
        _apply_dark(ax, "Net Worth Over Time", "Date", "Cumulative Balance (USD)")
        plt.xticks(rotation=45, ha="right")
        # show only a subset of x-ticks if many
        if len(dates) > 15:
            step = len(dates) // 12
            ax.set_xticks(dates[::step])
        path = _save(fig, "chart_net_worth")
        con.print(f"[green]✅  Chart saved → {path}[/green]")
        self._try_open(path)

    # ── open file helper ──────────────────────────────────
    def _try_open(self, path: str):
        """Try to open the saved PNG with the system viewer."""
        import subprocess, sys
        try:
            if sys.platform == "win32":
                os.startfile(path)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
        except Exception:
            pass
