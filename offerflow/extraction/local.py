"""Conservative, deterministic Offer text extraction.

This deliberately returns candidate fields only. The user must Review them before save.
"""
from __future__ import annotations

import re
from datetime import datetime

DATE_PATTERNS = (
    r"\b(\d{4}-\d{2}-\d{2})\b",
    r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{4})\b",
    r"\b(\d{1,2}\s+(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+\d{4})\b",
)

def _date(value: str) -> str | None:
    value = value.strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d %B %Y", "%d %b %Y"):
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            pass
    return None

def _label(text: str, labels: tuple[str, ...]) -> str:
    for label in labels:
        match = re.search(rf"(?im)^\s*{re.escape(label)}\s*[:\-]\s*(.+?)\s*$", text)
        if match:
            return match.group(1).strip()
    return ""

def _deadline(text: str, keywords: tuple[str, ...]) -> str | None:
    for line in text.splitlines():
        if not any(k.lower() in line.lower() for k in keywords):
            continue
        for pattern in DATE_PATTERNS:
            match = re.search(pattern, line, re.I)
            if match:
                return _date(match.group(1))
    return None

def extract_candidates(text: str) -> dict:
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("Offer text is empty")
    return {
        "student_name": _label(cleaned, ("Student", "Student Name", "Applicant", "Applicant Name")),
        "university": _label(cleaned, ("University", "Institution")),
        "programme": _label(cleaned, ("Programme", "Program", "Course")),
        "accept_deadline": _deadline(cleaned, ("accept", "reply", "respond")),
        "deposit_deadline": _deadline(cleaned, ("deposit", "payment")),
        "notes": "",
        "extraction_method": "local",
        "review_required": True,
    }
