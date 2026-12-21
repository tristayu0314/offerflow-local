"""Optional, fully local OCR helpers.

Tesseract runs as a local process. No image or extracted text is uploaded.
"""
from __future__ import annotations

import shutil
from io import BytesIO

from PIL import Image
import pytesseract


class OCRUnavailable(RuntimeError):
    pass


def available() -> bool:
    return shutil.which("tesseract") is not None


def image_text(content: bytes, *, languages: str = "eng") -> str:
    if not available():
        raise OCRUnavailable(
            "Local OCR needs Tesseract. Install Tesseract on this computer, then restart OfferFlow."
        )
    try:
        image = Image.open(BytesIO(content))
        image.load()
        if image.mode not in ("RGB", "L"):
            image = image.convert("RGB")
        return pytesseract.image_to_string(image, lang=languages).strip()
    except pytesseract.TesseractNotFoundError as exc:
        raise OCRUnavailable("Tesseract was not found on this computer.") from exc
    except Exception as exc:
        raise ValueError("Local OCR could not read this image.") from exc
