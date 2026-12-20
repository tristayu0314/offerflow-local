import tempfile
import unittest
from pathlib import Path

from offerflow.web import create_app


class WebFlowTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.app = create_app(Path(self.tmp.name) / "web.sqlite3")
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def test_extract_requires_text(self):
        r = self.client.post("/api/extract", json={"text": ""})
        self.assertEqual(r.status_code, 400)

    def test_review_confirmation_is_mandatory(self):
        payload = {"student_name":"Alex","university":"A","programme":"MSc"}
        r = self.client.post("/api/offers", json=payload)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.client.get("/api/offers").get_json(), [])

    def test_upload_review_track_api_flow(self):
        text = """Student Name: Alex Li
University: University A
Programme: MSc Psychology
Accept deadline: 27 December 2026
Deposit deadline: 23 December 2026"""
        extracted = self.client.post("/api/extract", json={"text": text})
        self.assertEqual(extracted.status_code, 200)
        candidate = extracted.get_json()
        self.assertTrue(candidate["review_required"])
        self.assertEqual(candidate["accept_deadline"], "2026-12-27")

        candidate["review_confirmed"] = True
        saved = self.client.post("/api/offers", json=candidate)
        self.assertEqual(saved.status_code, 201)
        offer = saved.get_json()

        self.client.patch(f"/api/offers/{offer['id']}/deposit", json={"status":"paid"})
        self.client.patch(f"/api/offers/{offer['id']}/final-choice", json={"selected":True})
        tracked = self.client.get("/api/offers").get_json()
        self.assertEqual(len(tracked), 1)
        self.assertEqual(tracked[0]["deposit_status"], "paid")
        self.assertEqual(tracked[0]["final_choice"], 1)


if __name__ == "__main__":
    unittest.main()
