"""core/database.py — SQLite database layer for all financial data."""

import sqlite3, os, json, datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "bank.db")

def get_conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_conn()
    c = conn.cursor()

    # accounts / wallets
    c.execute("""CREATE TABLE IF NOT EXISTS accounts (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        name      TEXT    NOT NULL UNIQUE,
        type      TEXT    NOT NULL DEFAULT 'checking',
        currency  TEXT    NOT NULL DEFAULT 'USD',
        balance   REAL    NOT NULL DEFAULT 0.0,
        color     TEXT    DEFAULT '#00bcd4',
        created   TEXT    DEFAULT (datetime('now'))
    )""")

    # transactions
    c.execute("""CREATE TABLE IF NOT EXISTS transactions (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        account_id  INTEGER NOT NULL REFERENCES accounts(id),
        type        TEXT    NOT NULL,
        category    TEXT    DEFAULT 'General',
        amount      REAL    NOT NULL,
        description TEXT,
        date        TEXT    DEFAULT (date('now')),
        created     TEXT    DEFAULT (datetime('now'))
    )""")

    # transfers between accounts
    c.execute("""CREATE TABLE IF NOT EXISTS transfers (
        id           INTEGER PRIMARY KEY AUTOINCREMENT,
        from_account INTEGER REFERENCES accounts(id),
        to_account   INTEGER REFERENCES accounts(id),
        amount       REAL    NOT NULL,
        note         TEXT,
        date         TEXT    DEFAULT (datetime('now'))
    )""")

    # budget limits per category
    c.execute("""CREATE TABLE IF NOT EXISTS budgets (
        id       INTEGER PRIMARY KEY AUTOINCREMENT,
        category TEXT    NOT NULL UNIQUE,
        monthly  REAL    NOT NULL,
        color    TEXT    DEFAULT '#ff9800'
    )""")

    # stock / crypto portfolio holdings
    c.execute("""CREATE TABLE IF NOT EXISTS portfolio (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        symbol    TEXT    NOT NULL,
        asset_type TEXT   NOT NULL DEFAULT 'stock',
        qty       REAL    NOT NULL,
        buy_price REAL    NOT NULL,
        date      TEXT    DEFAULT (date('now')),
        note      TEXT
    )""")

    # loan records
    c.execute("""CREATE TABLE IF NOT EXISTS loans (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        name        TEXT NOT NULL,
        principal   REAL NOT NULL,
        rate        REAL NOT NULL,
        months      INTEGER NOT NULL,
        start_date  TEXT DEFAULT (date('now')),
        note        TEXT
    )""")

    conn.commit()
    conn.close()

# ── helpers ────────────────────────────────────────────────
def fetchall(sql, params=()):
    c = get_conn(); rows = c.execute(sql, params).fetchall(); c.close()
    return [dict(r) for r in rows]

def fetchone(sql, params=()):
    c = get_conn(); row = c.execute(sql, params).fetchone(); c.close()
    return dict(row) if row else None

def execute(sql, params=()):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(sql, params)
    lid = cursor.lastrowid
    conn.commit()
    conn.close()
    return lid
