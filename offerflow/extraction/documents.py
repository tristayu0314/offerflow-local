"""Local in-memory text extraction from supported Offer documents."""
from __future__ import annotations

from io import BytesIO
from pathlib import Path

from docx import Document
from pypdf import PdfReader

MAX_FILE_BYTES = 15 * 1024 * 1024
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}
SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", *IMAGE_EXTENSIONS}


class DocumentParseError(ValueError):
    pass


def extract_text(filename: str, content: bytes) -> str:
    ext = Path(filename or "").suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise DocumentParseError("Unsupported file type. Use PDF, DOCX, TXT, JPG, JPEG, or PNG.")
    if not content:
        raise DocumentParseError("The uploaded file is empty.")
    if len(content) > MAX_FILE_BYTES:
        raise DocumentParseError("File is too large. Maximum size is 15 MB.")

    if ext in IMAGE_EXTENSIONS:
        raise DocumentParseError(
            "Image accepted, but local OCR is not installed yet. JPG/PNG OCR will be processed on this computer without uploading the image."
        )

    try:
        if ext == ".pdf":
            reader = PdfReader(BytesIO(content))
            text = "\n".join((page.extract_text() or "") for page in reader.pages)
        elif ext == ".docx":
            doc = Document(BytesIO(content))
            parts = [p.text for p in doc.paragraphs]
            for table in doc.tables:
                for row in table.rows:
                    parts.append(" | ".join(cell.text for cell in row.cells))
            text = "\n".join(parts)
        else:
            text = content.decode("utf-8-sig")
    except Exception as exc:
        raise DocumentParseError("Could not read this document locally.") from exc

    text = text.strip()
    if not text:
        if ext == ".pdf":
            raise DocumentParseError(
                "No selectable text was found in this PDF. It may be scanned; local OCR support is being added."
            )
        raise DocumentParseError("No readable text was found in this document.")
    return text
