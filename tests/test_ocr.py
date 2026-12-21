import io
import unittest
from unittest.mock import patch

from offerflow.extraction.documents import DocumentParseError, extract_text
from offerflow.extraction.ocr import OCRUnavailable


class OCRRoutingTest(unittest.TestCase):
    @patch("offerflow.extraction.documents.image_text")
    def test_png_routes_to_local_ocr(self, ocr):
        ocr.return_value = "Student: Alex\nUniversity: A"
        text = extract_text("offer.png", b"fake-image")
        self.assertIn("Student: Alex", text)
        ocr.assert_called_once_with(b"fake-image")

    @patch("offerflow.extraction.documents.image_text")
    def test_jpg_routes_to_local_ocr(self, ocr):
        ocr.return_value = "Programme: MSc"
        self.assertEqual(extract_text("offer.jpg", b"fake"), "Programme: MSc")

    @patch("offerflow.extraction.documents.image_text")
    def test_missing_tesseract_has_clear_error(self, ocr):
        ocr.side_effect = OCRUnavailable("Local OCR needs Tesseract.")
        with self.assertRaisesRegex(DocumentParseError, "Tesseract"):
            extract_text("offer.png", b"fake")


if __name__ == "__main__":
    unittest.main()
