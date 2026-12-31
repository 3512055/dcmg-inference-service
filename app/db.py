"""SQLite data access layer for atomic inference-quota / stock deduction.

Layering principle (Model / Repository layer):
- Isolates all SQL and connection lifecycle inside `app/db.py` so `app/main.py`
  remains a clean HTTP router without raw SQL scattered across endpoints.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "data" / "service.db"


def get_connection(db_path: Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(db_path, timeout=10)


def init_db(db_path: Path = DEFAULT_DB_PATH, default_quota: int = 100) -> None:
    """Create quota table if missing and seed default SKU=1 if empty."""
    conn = get_connection(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sku_quota (
                sku_id INTEGER PRIMARY KEY,
                remaining INTEGER NOT NULL
            )
            """
        )
        existing = conn.execute("SELECT remaining FROM sku_quota WHERE sku_id = 1").fetchone()
        if existing is None:
            conn.execute("INSERT INTO sku_quota (sku_id, remaining) VALUES (1, ?)", (default_quota,))
        conn.commit()
    finally:
        conn.close()


def reset_quota(sku_id: int, remaining: int, db_path: Path = DEFAULT_DB_PATH) -> None:
    """Set exact quota for a SKU (used by tests and admin resets)."""
    conn = get_connection(db_path)
    try:
        conn.execute(
            """
            INSERT INTO sku_quota (sku_id, remaining) VALUES (?, ?)
            ON CONFLICT(sku_id) DO UPDATE SET remaining = excluded.remaining
            """,
            (sku_id, remaining),
        )
        conn.commit()
    finally:
        conn.close()


def get_quota(sku_id: int, db_path: Path = DEFAULT_DB_PATH) -> Optional[int]:
    """Read current remaining quota for `sku_id`, or None if not found."""
    conn = get_connection(db_path)
    try:
        row = conn.execute("SELECT remaining FROM sku_quota WHERE sku_id = ?", (sku_id,)).fetchone()
        return int(row[0]) if row else None
    finally:
        conn.close()


def consume_quota_atomic(sku_id: int, db_path: Path = DEFAULT_DB_PATH) -> bool:
    """Atomically deduct 1 unit of quota if `remaining > 0` (zero oversell)."""
    conn = get_connection(db_path)
    try:
        cursor = conn.execute(
            "UPDATE sku_quota SET remaining = remaining - 1 WHERE sku_id = ? AND remaining > 0",
            (sku_id,),
        )
        conn.commit()
        return cursor.rowcount == 1
    finally:
        conn.close()
