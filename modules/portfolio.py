"""modules/portfolio.py — Stock & crypto portfolio tracker with live P&L."""

from rich.console import Console
from rich.table   import Table
from rich         import box
from core.database import fetchall, execute
from modules.rates import RatesManager

con   = Console()
rates = RatesManager()

class PortfolioManager:

    def add_interactive(self) -> str:
        symbol = con.input("[cyan]Symbol (e.g. AAPL, BTC):[/cyan] ").strip().upper()
        if not symbol: return "Symbol required."
        con.print("  Types: stock, crypto")
        atype  = con.input("[cyan]Type (stock/crypto):[/cyan] ").strip().lower()
        if atype not in ("stock","crypto"): atype = "stock"
        try:
            qty   = float(con.input("[cyan]Quantity:[/cyan] ").strip())
            price = float(con.input("[cyan]Buy price per unit (USD):[/cyan] ").strip())
        except ValueError:
            return "Invalid number."
        note = con.input("[cyan]Note (optional):[/cyan] ").strip()
        execute(
            "INSERT INTO portfolio (symbol,asset_type,qty,buy_price,note) VALUES (?,?,?,?,?)",
            (symbol, atype, qty, price, note))
        return f"✅  Added {qty} × {symbol} @ ${price:,.2f} to portfolio."

    def remove(self, id_str: str) -> str:
        try:   pid = int(id_str)
        except: return "Provide a valid numeric ID."
        row = fetchall("SELECT * FROM portfolio WHERE id=?", (pid,))
        if not row: return f"No holding with ID {pid}."
        execute("DELETE FROM portfolio WHERE id=?", (pid,))
        return f"Removed holding #{pid}."

    def _live_price(self, symbol: str, atype: str) -> float | None:
        try:
            if atype == "crypto":
                import requests
                r = requests.get(
                    "https://api.coingecko.com/api/v3/simple/price",
                    params={"ids": symbol.lower(), "vs_currencies": "usd"},
                    timeout=6)
                data = r.json()
                # try symbol directly, then common mappings
                mappings = {
                    "BTC":"bitcoin","ETH":"ethereum","BNB":"binancecoin",
                    "SOL":"solana","ADA":"cardano","DOGE":"dogecoin",
                    "XRP":"ripple","DOT":"polkadot","LTC":"litecoin",
                }
                key = mappings.get(symbol.upper(), symbol.lower())
                r2 = requests.get(
                    "https://api.coingecko.com/api/v3/simple/price",
                    params={"ids": key, "vs_currencies": "usd"}, timeout=6)
                d2 = r2.json()
                if key in d2:
                    return float(d2[key]["usd"])
            else:
                # Yahoo Finance unofficial quote
                import requests
                url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
                headers = {"User-Agent": "Mozilla/5.0"}
                r = requests.get(url, headers=headers, timeout=6)
                data = r.json()
                price = data["chart"]["result"][0]["meta"]["regularMarketPrice"]
                return float(price)
        except Exception:
            return None

    def table(self):
        rows = fetchall("SELECT * FROM portfolio ORDER BY id")
        t = Table(title="Portfolio Holdings", box=box.ROUNDED,
                  border_style="cyan", header_style="bold cyan")
        t.add_column("ID",       style="dim",   justify="right")
        t.add_column("Symbol",   style="bold white")
        t.add_column("Type",     style="dim")
        t.add_column("Qty",      justify="right")
        t.add_column("Buy $",    justify="right", style="dim")
        t.add_column("Now $",    justify="right")
        t.add_column("Invested", justify="right", style="cyan")
        t.add_column("Value",    justify="right", style="bold")
        t.add_column("P&L",      justify="right", style="bold")
        t.add_column("P&L %",    justify="right")

        total_inv = total_val = 0
        for r in rows:
            invested = r["qty"] * r["buy_price"]
            live     = self._live_price(r["symbol"], r["asset_type"])
            if live:
                value  = r["qty"] * live
                pnl    = value - invested
                pct    = (pnl / invested * 100) if invested else 0
                color  = "green" if pnl >= 0 else "red"
                sign   = "+" if pnl >= 0 else ""
                now_s  = f"{live:,.4f}"
                val_s  = f"[{color}]{value:,.2f}[/{color}]"
                pnl_s  = f"[{color}]{sign}{pnl:,.2f}[/{color}]"
                pct_s  = f"[{color}]{sign}{pct:.1f}%[/{color}]"
                total_inv += invested
                total_val += value
            else:
                value = invested
                now_s = "[dim]N/A[/dim]"
                val_s = pnl_s = pct_s = "[dim]?[/dim]"
                total_inv += invested

            t.add_row(str(r["id"]), r["symbol"], r["asset_type"],
                      f"{r['qty']:g}", f"{r['buy_price']:,.4f}",
                      now_s, f"{invested:,.2f}", val_s, pnl_s, pct_s)

        if rows:
            overall_pnl = total_val - total_inv
            c = "green" if overall_pnl >= 0 else "red"
            t.add_section()
            t.add_row("","[bold]TOTAL[/bold]","","","","",
                      f"[cyan]{total_inv:,.2f}[/cyan]",
                      f"[bold {c}]{total_val:,.2f}[/bold {c}]",
                      f"[bold {c}]{overall_pnl:+,.2f}[/bold {c}]","")
        return t

    def total_value(self) -> str:
        rows = fetchall("SELECT * FROM portfolio")
        total_inv = total_val = 0
        for r in rows:
            inv  = r["qty"] * r["buy_price"]
            live = self._live_price(r["symbol"], r["asset_type"])
            total_inv += inv
            total_val += r["qty"] * live if live else inv
        pnl = total_val - total_inv
        c   = "green" if pnl >= 0 else "red"
        return (f"Invested: ${total_inv:,.2f}  |  "
                f"Current Value: ${total_val:,.2f}  |  "
                f"P&L: {'+' if pnl>=0 else ''}{pnl:,.2f} ({pnl/total_inv*100 if total_inv else 0:.1f}%)")

    def get_allocation(self):
        """For pie chart — symbol: current value."""
        rows = fetchall("SELECT * FROM portfolio")
        result = {}
        for r in rows:
            live = self._live_price(r["symbol"], r["asset_type"])
            val  = r["qty"] * (live if live else r["buy_price"])
            result[r["symbol"]] = result.get(r["symbol"], 0) + val
        return result
