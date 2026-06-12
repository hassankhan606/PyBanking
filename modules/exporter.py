"""modules/exporter.py — Export transactions to CSV and full data to JSON."""

import csv, json, os, datetime
from core.database import fetchall

EXPORT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "exports")

def _ensure_dir():
    os.makedirs(EXPORT_DIR, exist_ok=True)

class Exporter:

    def to_csv(self) -> str:
        _ensure_dir()
        rows = fetchall(
            "SELECT t.id, t.date, a.name as account, t.type, t.category, "
            "t.amount, t.description "
            "FROM transactions t JOIN accounts a ON t.account_id=a.id "
            "ORDER BY t.date DESC")
        fname = os.path.join(EXPORT_DIR,
            f"transactions_{datetime.date.today().isoformat()}.csv")
        with open(fname, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["id","date","account","type",
                                                   "category","amount","description"])
            writer.writeheader()
            writer.writerows(rows)
        return f"✅  Exported {len(rows)} transactions → {fname}"

    def to_json(self) -> str:
        _ensure_dir()
        data = {
            "exported":    datetime.datetime.now().isoformat(),
            "accounts":    fetchall("SELECT * FROM accounts"),
            "transactions":fetchall(
                "SELECT t.*, a.name as account_name FROM transactions t "
                "JOIN accounts a ON t.account_id=a.id ORDER BY t.date DESC"),
            "transfers":   fetchall(
                "SELECT tr.*, a1.name as from_name, a2.name as to_name "
                "FROM transfers tr "
                "JOIN accounts a1 ON tr.from_account=a1.id "
                "JOIN accounts a2 ON tr.to_account=a2.id"),
            "portfolio":   fetchall("SELECT * FROM portfolio"),
            "loans":       fetchall("SELECT * FROM loans"),
            "budgets":     fetchall("SELECT * FROM budgets"),
        }
        fname = os.path.join(EXPORT_DIR,
            f"full_export_{datetime.date.today().isoformat()}.json")
        with open(fname, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)
        total = sum(len(v) for v in data.values() if isinstance(v, list))
        return f"✅  Full data exported ({total} records) → {fname}"

    def monthly_summary_csv(self) -> str:
        _ensure_dir()
        rows = fetchall(
            "SELECT strftime('%Y-%m', date) as month, type, category, "
            "SUM(amount) as total, COUNT(*) as count "
            "FROM transactions GROUP BY month, type, category ORDER BY month DESC")
        fname = os.path.join(EXPORT_DIR,
            f"monthly_summary_{datetime.date.today().isoformat()}.csv")
        with open(fname, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["month","type","category","total","count"])
            writer.writeheader()
            writer.writerows(rows)
        return f"✅  Monthly summary exported ({len(rows)} rows) → {fname}"
