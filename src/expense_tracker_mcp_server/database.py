import os
import sqlite3
import tempfile
from datetime import date
from pathlib import Path
from typing import Any

# Prefer the project database locally, but fall back to a writable temporary
# directory when the application source (such as /app in FastMCP Cloud) is
# mounted read-only.
PROJECT_DB_PATH = Path(__file__).resolve().parents[2] / "expenses.db"
DEFAULT_DB_PATH = PROJECT_DB_PATH if os.access(PROJECT_DB_PATH.parent, os.W_OK) else Path(tempfile.gettempdir()) / "expenses.db"
DB_PATH = Path(os.environ.get("EXPENSE_DB_PATH", DEFAULT_DB_PATH)).expanduser()


def get_conn() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                expense_date TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                payment_mode TEXT DEFAULT 'UPI',
                note TEXT DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS budgets (
                category TEXT PRIMARY KEY,
                monthly_limit REAL NOT NULL
            );
            """
        )


def add_record(amount: float, category: str, payment_mode: str, note: str, expense_date: str | None) -> int:
    entry_date = expense_date or date.today().isoformat()
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO expenses (expense_date, amount, category, payment_mode, note) VALUES (?, ?, ?, ?, ?)",
            (entry_date, amount, category.strip().title(), payment_mode.strip(), note.strip()),
        )
        return int(cur.lastrowid or 0)


def get_records(category: str | None = None, month: str | None = None, limit: int = 25) -> list[dict[str, Any]]:
    query = "SELECT * FROM expenses WHERE 1=1"
    params: list[Any] = []
    if category:
        query += " AND LOWER(category) = LOWER(?)"
        params.append(category.strip())
    if month:  # Expects YYYY-MM
        query += " AND expense_date LIKE ?"
        params.append(f"{month}%")
    query += " ORDER BY expense_date DESC, id DESC LIMIT ?"
    params.append(limit)

    with get_conn() as conn:
        return [dict(r) for r in conn.execute(query, params).fetchall()]


def category_summary(month: str | None = None) -> list[dict[str, Any]]:
    target_month = month or date.today().strftime("%Y-%m")
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT 
                e.category,
                COUNT(e.id) AS transactions,
                ROUND(SUM(e.amount), 2) AS spent,
                b.monthly_limit
            FROM expenses e
            LEFT JOIN budgets b ON LOWER(e.category) = LOWER(b.category)
            WHERE e.expense_date LIKE ?
            GROUP BY e.category
            ORDER BY spent DESC
            """,
            (f"{target_month}%",),
        ).fetchall()
        return [dict(r) for r in rows]


def upsert_budget(category: str, monthly_limit: float) -> None:
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO budgets (category, monthly_limit)
            VALUES (?, ?)
            ON CONFLICT(category) DO UPDATE SET monthly_limit = excluded.monthly_limit
            """,
            (category.strip().title(), monthly_limit),
        )


def delete_record(expense_id: int) -> bool:
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        return cur.rowcount > 0
