# 🏦 PyBank — Digital Finance System v4.0

> A full-featured personal banking & finance tracker built in Python.  
> Terminal UI + Live Charts + Free APIs + SQLite + CSV/JSON export.

---

## ✨ Features

| Feature | Commands |
|---|---|
| 💳 Multiple Accounts/Wallets | `acc new`, `acc list`, `acc delete`, `acc rename` |
| 💰 Deposits & Withdrawals | `deposit`, `withdraw` |
| 📋 Transaction History | `history`, `history <account>`, `summary` |
| 🔄 Account Transfers | `transfer`, `thistory` |
| 📈 Stock Portfolio | `port add`, `port list`, `port value`, `port remove` |
| 💱 Live Forex Rates | `rates`, `convert` |
| 🪙 Live Crypto Prices | `crypto` |
| 📊 Stock Quotes | `stocks AAPL` |
| 🏦 Loan Tracker + EMI | `loan add`, `loan list`, `emi` |
| 🎯 Budget Limits | `budget set`, `budget status` |
| 📉 Charts (5 types) | `chart balance/spending/history/portfolio/net` |
| 📤 CSV Export | `export csv`, `export json`, `export summary` |
| 📊 Dashboard | `dashboard` |

---

## 🚀 Quick Start

```bash
git clone https://github.com/hassankhan606/PyBank.git
cd PyBank
pip install -r requirements.txt
python bank.py
```

---

## 🔑 APIs Used (all free, no key needed)

| API | Used for |
|---|---|
| exchangerate-api.com | Live forex rates |
| coingecko.com | Crypto prices |
| Yahoo Finance (unofficial) | Stock quotes & portfolio P&L |
| Built-in SQLite | All data storage |

---

## 📁 Project Structure

```
PyBank/
├── bank.py              ← Entry point
├── requirements.txt
├── README.md
├── core/
│   ├── boot.py          ← Dependency checker
│   ├── app.py           ← UI loop + dispatcher
│   └── database.py      ← SQLite layer
├── modules/
│   ├── accounts.py      ← Account management
│   ├── transactions.py  ← Deposits, withdrawals, history
│   ├── transfer.py      ← Inter-account transfers
│   ├── portfolio.py     ← Stock & crypto portfolio
│   ├── loans.py         ← Loan tracker + EMI calculator
│   ├── budgets.py       ← Monthly budgets
│   ├── rates.py         ← Live forex, crypto, stocks
│   └── exporter.py      ← CSV & JSON exports
├── charts/
│   └── chart_engine.py  ← All matplotlib charts
├── data/
│   └── bank.db          ← SQLite database (auto-created)
└── exports/             ← CSV/JSON/PNG exports go here
```

---

## 📊 Chart Types

- **`chart balance`** — Bar chart of all account balances
- **`chart spending`** — Pie chart of spending by category this month
- **`chart history`** — Income vs expense line chart over time
- **`chart portfolio`** — Portfolio allocation pie chart
- **`chart net`** — Net worth growth over time

Charts are saved as PNG in the `exports/` folder and auto-open on Windows/Mac/Linux.

---

## 💡 EMI Formula

```
EMI = P × r × (1+r)^n / ((1+r)^n - 1)

P = Principal
r = Monthly interest rate (annual rate / 12 / 100)
n = Number of months
```

---

*Built with Python, Rich, Matplotlib, SQLite, and free public APIs.*
