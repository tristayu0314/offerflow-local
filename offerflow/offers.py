"""Offer business rules.

Acceptance and deposit are deliberately independent.
Final Choice is unique per student and drives Refund Needed for other paid deposits.
"""
from __future__ import annotations

import sqlite3
from typing import Any

ACCEPTANCE_STATUSES = {"unknown", "pending", "accepted", "declined"}
DEPOSIT_STATUSES = {"unknown", "pending", "paid", "not_required", "waived"}


def _row(conn: sqlite3.Connection, offer_id: int) -> sqlite3.Row:
    row = conn.execute("SELECT * FROM offers WHERE id = ?", (offer_id,)).fetchone()
    if row is None:
        raise KeyError(f"Offer {offer_id} does not exist")
    return row


def _normalise_student(name: str) -> str:
    value = " ".join(name.split())
    if not value:
        raise ValueError("student_name is required")
    return value


def create_offer(
    conn: sqlite3.Connection,
    *,
    student_name: str,
    university: str,
    programme: str,
    accept_deadline: str | None = None,
    deposit_deadline: str | None = None,
    notes: str = "",
) -> dict[str, Any]:
    student_name = _normalise_student(student_name)
    university = university.strip()
    programme = programme.strip()
    if not university or not programme:
        raise ValueError("university and programme are required")

    with conn:
        cursor = conn.execute(
            """
            INSERT INTO offers(
                student_name, university, programme,
                accept_deadline, deposit_deadline, notes
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                student_name,
                university,
                programme,
                accept_deadline or None,
                deposit_deadline or None,
                notes.strip(),
            ),
        )
    return dict(_row(conn, cursor.lastrowid))


def list_offers(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    rows = conn.execute(
        "SELECT * FROM offers ORDER BY student_name COLLATE NOCASE, id"
    ).fetchall()
    return [dict(row) for row in rows]


def update_acceptance(
    conn: sqlite3.Connection, offer_id: int, status: str
) -> dict[str, Any]:
    if status not in ACCEPTANCE_STATUSES:
        raise ValueError(f"Invalid acceptance status: {status}")
    _row(conn, offer_id)
    with conn:
        conn.execute(
            "UPDATE offers SET acceptance_status=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
            (status, offer_id),
        )
    return dict(_row(conn, offer_id))


def update_deposit(
    conn: sqlite3.Connection, offer_id: int, status: str
) -> dict[str, Any]:
    if status not in DEPOSIT_STATUSES:
        raise ValueError(f"Invalid deposit status: {status}")
    offer = _row(conn, offer_id)
    with conn:
        conn.execute(
            "UPDATE offers SET deposit_status=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
            (status, offer_id),
        )
        _recompute_refunds(conn, offer["student_name"])
    return dict(_row(conn, offer_id))


def set_final_choice(
    conn: sqlite3.Connection, offer_id: int, selected: bool = True
) -> dict[str, Any]:
    offer = _row(conn, offer_id)
    student = offer["student_name"]

    with conn:
        if selected:
            conn.execute(
                "UPDATE offers SET final_choice=0 WHERE student_name=? COLLATE NOCASE",
                (student,),
            )
            conn.execute(
                "UPDATE offers SET final_choice=1, refund_needed=0, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                (offer_id,),
            )
        else:
            conn.execute(
                "UPDATE offers SET final_choice=0, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                (offer_id,),
            )
        _recompute_refunds(conn, student)
    return dict(_row(conn, offer_id))


def _recompute_refunds(conn: sqlite3.Connection, student_name: str) -> None:
    chosen = conn.execute(
        """
        SELECT id FROM offers
        WHERE student_name=? COLLATE NOCASE AND final_choice=1
        LIMIT 1
        """,
        (student_name,),
    ).fetchone()

    conn.execute(
        "UPDATE offers SET refund_needed=0 WHERE student_name=? COLLATE NOCASE",
        (student_name,),
    )
    if chosen is not None:
        conn.execute(
            """
            UPDATE offers
            SET refund_needed=1
            WHERE student_name=? COLLATE NOCASE
              AND id<>?
              AND deposit_status='paid'
            """,
            (student_name, chosen["id"]),
        )
