import io
import tempfile
import unittest
from pathlib import Path

from docx import Document
from pypdf import PdfWriter

from offerflow.extraction.documents import DocumentParseError, extract_text
from offerflow.web import create_app


class DocumentUploadTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        app = create_app(Path(self.tmp.name) / "upload.sqlite3")
        app.config["TESTING"] = True
        self.client = app.test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def test_docx_is_parsed_in_memory_and_sent_to_review(self):
        buf = io.BytesIO()
        doc = Document()
        doc.add_paragraph("Student Name: Alex Li")
        doc.add_paragraph("University: University A")
        doc.add_paragraph("Programme: MSc Psychology")
        doc.add_paragraph("Accept deadline: 27 December 2026")
        doc.save(buf)
        r = self.client.post(
            "/api/extract-file",
            data={"file": (io.BytesIO(buf.getvalue()), "offer.docx")},
            content_type="multipart/form-data",
        )
        self.assertEqual(r.status_code, 200)
        data = r.get_json()
        self.assertEqual(data["student_name"], "Alex Li")
        self.assertEqual(data["accept_deadline"], "2026-12-27")
        self.assertTrue(data["review_required"])
        self.assertFalse(data["source_retained"])

    def test_txt_upload(self):
        raw = b"Student: Alex\nUniversity: A\nProgramme: MSc"
        r = self.client.post(
            "/api/extract-file",
            data={"file": (io.BytesIO(raw), "offer.txt")},
            content_type="multipart/form-data",
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["programme"], "MSc")

    def test_unsupported_type_is_rejected(self):
        r = self.client.post(
            "/api/extract-file",
            data={"file": (io.BytesIO(b"hello"), "offer.jpg")},
            content_type="multipart/form-data",
        )
        self.assertEqual(r.status_code, 400)

    def test_blank_pdf_reports_scanned_or_no_text(self):
        buf = io.BytesIO()
        writer = PdfWriter()
        writer.add_blank_page(width=100, height=100)
        writer.write(buf)
        with self.assertRaises(DocumentParseError):
            extract_text("scan.pdf", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
