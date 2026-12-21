"""Local in-memory text extraction from supported Offer documents."""
from __future__ import annotations

from io import BytesIO
from pathlib import Path

from docx import Document
from pypdf import PdfReader

from .ocr import OCRUnavailable, image_text

MAX_FILE_BYTES = 15 * 1024 * 1024
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}
SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", *IMAGE_EXTENSIONS}


class DocumentParseError(ValueError):
    pass


def _ocr_pdf(content: bytes) -> str:
    try:
        import fitz
    except ImportError as exc:
        raise DocumentParseError(
            "Scanned PDF OCR needs the local OCR extras. Reinstall OfferFlow with OCR support."
        ) from exc

    parts = []
    try:
        doc = fitz.open(stream=content, filetype="pdf")
        for page in doc:
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
            parts.append(image_text(pix.tobytes("png")))
    except OCRUnavailable as exc:
        raise DocumentParseError(str(exc)) from exc
    except Exception as exc:
        raise DocumentParseError("Local OCR could not read this scanned PDF.") from exc
    return "\n".join(parts).strip()


def extract_text(filename: str, content: bytes) -> str:
    ext = Path(filename or "").suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise DocumentParseError("Unsupported file type. Use PDF, DOCX, TXT, JPG, JPEG, or PNG.")
    if not content:
        raise DocumentParseError("The uploaded file is empty.")
    if len(content) > MAX_FILE_BYTES:
        raise DocumentParseError("File is too large. Maximum size is 15 MB.")

    try:
        if ext in IMAGE_EXTENSIONS:
            try:
                text = image_text(content)
            except OCRUnavailable as exc:
                raise DocumentParseError(str(exc)) from exc
        elif ext == ".pdf":
            reader = PdfReader(BytesIO(content))
            text = "\n".join((page.extract_text() or "") for page in reader.pages).strip()
            if not text:
                text = _ocr_pdf(content)
        elif ext == ".docx":
            doc = Document(BytesIO(content))
            parts = [p.text for p in doc.paragraphs]
            for table in doc.tables:
                for row in table.rows:
                    parts.append(" | ".join(cell.text for cell in row.cells))
            text = "\n".join(parts)
        else:
            text = content.decode("utf-8-sig")
    except DocumentParseError:
        raise
    except Exception as exc:
        raise DocumentParseError("Could not read this document locally.") from exc

    text = text.strip()
    if not text:
        raise DocumentParseError("No readable text was found after local extraction/OCR.")
    return text
