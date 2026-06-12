"""modules/rates.py — Live forex, crypto prices, stock quotes via free APIs."""

import requests
from rich.console import Console
from rich.table   import Table
from rich         import box

con = Console()

# Free APIs used:
# Forex  : exchangerate-api.com  (free tier, no key needed for base endpoint)
# Crypto : coingecko.com         (free, no key)
# Stocks : Yahoo Finance chart   (unofficial, no key)

class RatesManager:

    # ── FOREX ─────────────────────────────────────────────
    def get_rates(self, base: str = "USD") -> dict:
        try:
            r = requests.get(
                f"https://api.exchangerate-api.com/v4/latest/{base.upper()}",
                timeout=8)
            return r.json().get("rates", {})
        except Exception:
            return {}

    def forex_table(self, base: str = "USD"):
        rates = self.get_rates(base)
        MAJOR = ["EUR","GBP","JPY","CAD","AUD","CHF","CNY","INR",
                 "PKR","SGD","HKD","SEK","NOK","MXN","BRL","ZAR"]
        t = Table(title=f"Forex Rates (base: {base})", box=box.SIMPLE,
                  border_style="green", header_style="bold green")
        t.add_column("Currency", style="bold white")
        t.add_column("Rate",     justify="right", style="cyan")
        for cur in MAJOR:
            if cur in rates:
                t.add_row(cur, f"{rates[cur]:,.4f}")
        if not rates:
            t.add_row("[red]Could not fetch rates[/red]", "")
        return t

    def convert_interactive(self) -> str:
        try:
            amount   = float(con.input("[cyan]Amount:[/cyan] ").strip())
            from_cur = con.input("[cyan]From currency (e.g. USD):[/cyan] ").strip().upper()
            to_cur   = con.input("[cyan]To currency (e.g. EUR):[/cyan] ").strip().upper()
        except ValueError:
            return "Invalid input."
        rates = self.get_rates(from_cur)
        if not rates:
            return "Could not fetch exchange rates."
        if to_cur not in rates:
            return f"Currency '{to_cur}' not found."
        result = amount * rates[to_cur]
        return f"💱  {amount:,.2f} {from_cur} = [bold cyan]{result:,.4f} {to_cur}[/bold cyan]"

    # ── CRYPTO ────────────────────────────────────────────
    def crypto_table(self):
        COINS = [
            "bitcoin","ethereum","binancecoin","solana","cardano",
            "dogecoin","ripple","polkadot","litecoin","chainlink"
        ]
        try:
            ids = ",".join(COINS)
            r   = requests.get(
                "https://api.coingecko.com/api/v3/simple/price",
                params={"ids": ids, "vs_currencies": "usd",
                        "include_24hr_change": "true",
                        "include_market_cap": "true"},
                timeout=10)
            data = r.json()
        except Exception:
            data = {}

        t = Table(title="Top Crypto Prices", box=box.ROUNDED,
                  border_style="yellow", header_style="bold yellow")
        t.add_column("Coin",      style="bold white")
        t.add_column("Price USD", justify="right", style="cyan")
        t.add_column("24h %",     justify="right", style="bold")
        t.add_column("Mkt Cap",   justify="right", style="dim")

        for coin in COINS:
            if coin not in data: continue
            d    = data[coin]
            price= d.get("usd", 0)
            chg  = d.get("usd_24h_change", 0) or 0
            mcap = d.get("usd_market_cap", 0) or 0
            c    = "green" if chg >= 0 else "red"
            t.add_row(
                coin.capitalize(),
                f"${price:,.4f}" if price < 1 else f"${price:,.2f}",
                f"[{c}]{chg:+.2f}%[/{c}]",
                f"${mcap/1e9:.1f}B" if mcap > 1e9 else f"${mcap/1e6:.1f}M")
        return t

    # ── STOCKS ────────────────────────────────────────────
    def stock_quote(self, symbol: str):
        symbol = symbol.upper().strip()
        if not symbol:
            symbol = con.input("[cyan]Stock symbol (e.g. AAPL):[/cyan] ").strip().upper()
        try:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
            r   = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=8)
            meta= r.json()["chart"]["result"][0]["meta"]

            price    = meta.get("regularMarketPrice", 0)
            prev     = meta.get("chartPreviousClose", price)
            change   = price - prev
            pct      = (change / prev * 100) if prev else 0
            c        = "green" if change >= 0 else "red"
            currency = meta.get("currency", "USD")
            name     = meta.get("longName") or meta.get("shortName") or symbol
            high52   = meta.get("fiftyTwoWeekHigh", 0)
            low52    = meta.get("fiftyTwoWeekLow", 0)
            volume   = meta.get("regularMarketVolume", 0)

            t = Table(title=f"Stock: {symbol}", box=box.SIMPLE,
                      border_style="blue", header_style="bold blue")
            t.add_column("Field", style="bold cyan")
            t.add_column("Value", style="white")
            t.add_row("Name",          name)
            t.add_row("Symbol",        symbol)
            t.add_row("Price",         f"[bold {c}]{currency} {price:,.2f}[/bold {c}]")
            t.add_row("Change",        f"[{c}]{change:+.2f} ({pct:+.2f}%)[/{c}]")
            t.add_row("52W High",      f"{high52:,.2f}")
            t.add_row("52W Low",       f"{low52:,.2f}")
            t.add_row("Volume",        f"{volume:,}")
            return t
        except Exception as e:
            return f"[red]Could not fetch quote for '{symbol}': {e}[/red]"
