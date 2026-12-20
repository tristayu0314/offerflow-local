"""SQLite connection and additive schema migrations."""
from __future__ import annotations

import sqlite3
from pathlib import Path

from .paths import database_path

SCHEMA_VERSION = 1

SCHEMA_V1 = """
CREATE TABLE IF NOT EXISTS schema_migrations (
    version INTEGER PRIMARY KEY,
    applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS offers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT NOT NULL,
    university TEXT NOT NULL,
    programme TEXT NOT NULL,
    accept_deadline TEXT,
    acceptance_status TEXT NOT NULL DEFAULT 'unknown'
        CHECK (acceptance_status IN ('unknown', 'pending', 'accepted', 'declined')),
    deposit_deadline TEXT,
    deposit_status TEXT NOT NULL DEFAULT 'unknown'
        CHECK (deposit_status IN ('unknown', 'pending', 'paid', 'not_required', 'waived')),
    final_choice INTEGER NOT NULL DEFAULT 0 CHECK (final_choice IN (0, 1)),
    refund_needed INTEGER NOT NULL DEFAULT 0 CHECK (refund_needed IN (0, 1)),
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_offers_student
    ON offers(student_name COLLATE NOCASE);
CREATE INDEX IF NOT EXISTS idx_offers_accept_deadline
    ON offers(accept_deadline);
CREATE INDEX IF NOT EXISTS idx_offers_deposit_deadline
    ON offers(deposit_deadline);
CREATE INDEX IF NOT EXISTS idx_offers_final_choice
    ON offers(student_name COLLATE NOCASE, final_choice);
"""


def connect(path: Path | str | None = None) -> sqlite3.Connection:
    db_path = Path(path) if path is not None else database_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    migrate(conn)
    return conn


def migrate(conn: sqlite3.Connection) -> None:
    with conn:
        conn.executescript(SCHEMA_V1)
        conn.execute(
            "INSERT OR IGNORE INTO schema_migrations(version) VALUES (?)",
            (SCHEMA_VERSION,),
        )
