"""Deadline calculations for local 7/3/1 reminders."""
from __future__ import annotations

from datetime import date, datetime
from typing import Iterable

DEFAULT_OFFSETS = (7, 3, 1)


def _parse(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def due_reminders(
    offers: Iterable[dict],
    *,
    today: date | None = None,
    offsets: tuple[int, ...] = DEFAULT_OFFSETS,
) -> list[dict]:
    today = today or date.today()
    result: list[dict] = []

    for offer in offers:
        deadlines = (
            ("accept", offer.get("accept_deadline"), offer.get("acceptance_status") == "accepted"),
            ("deposit", offer.get("deposit_deadline"), offer.get("deposit_status") in {"paid", "not_required", "waived"}),
        )
        for kind, raw_date, complete in deadlines:
            deadline = _parse(raw_date)
            if deadline is None or complete:
                continue
            days = (deadline - today).days
            if days in offsets:
                result.append(
                    {
                        "offer_id": offer["id"],
                        "student_name": offer["student_name"],
                        "university": offer["university"],
                        "programme": offer["programme"],
                        "kind": kind,
                        "deadline": deadline.isoformat(),
                        "days_remaining": days,
                    }
                )
    return result
