import tempfile
import unittest
from pathlib import Path

from offerflow.db import connect
from offerflow.offers import (
    create_offer,
    list_offers,
    set_final_choice,
    update_acceptance,
    update_deposit,
)


class OfferRulesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.conn = connect(Path(self.tmp.name) / "test.sqlite3")

    def tearDown(self):
        self.conn.close()
        self.tmp.cleanup()

    def test_acceptance_and_deposit_are_independent(self):
        offer = create_offer(
            self.conn,
            student_name="Alex Li",
            university="University A",
            programme="MSc A",
        )
        update_acceptance(self.conn, offer["id"], "accepted")
        current = list_offers(self.conn)[0]
        self.assertEqual(current["acceptance_status"], "accepted")
        self.assertEqual(current["deposit_status"], "unknown")

    def test_multiple_offers_same_student(self):
        create_offer(self.conn, student_name="Alex Li", university="A", programme="MSc A")
        create_offer(self.conn, student_name="Alex Li", university="B", programme="MSc B")
        self.assertEqual(len(list_offers(self.conn)), 2)

    def test_final_choice_is_unique_and_paid_other_offer_needs_refund(self):
        first = create_offer(self.conn, student_name="Alex Li", university="A", programme="MSc A")
        second = create_offer(self.conn, student_name="Alex Li", university="B", programme="MSc B")
        update_deposit(self.conn, first["id"], "paid")
        update_deposit(self.conn, second["id"], "paid")

        set_final_choice(self.conn, second["id"], True)
        rows = {row["id"]: row for row in list_offers(self.conn)}
        self.assertEqual(rows[first["id"]]["final_choice"], 0)
        self.assertEqual(rows[first["id"]]["refund_needed"], 1)
        self.assertEqual(rows[second["id"]]["final_choice"], 1)
        self.assertEqual(rows[second["id"]]["refund_needed"], 0)

        set_final_choice(self.conn, first["id"], True)
        rows = {row["id"]: row for row in list_offers(self.conn)}
        self.assertEqual(rows[first["id"]]["final_choice"], 1)
        self.assertEqual(rows[first["id"]]["refund_needed"], 0)
        self.assertEqual(rows[second["id"]]["final_choice"], 0)
        self.assertEqual(rows[second["id"]]["refund_needed"], 1)

    def test_cancel_final_choice_clears_refund_flags(self):
        first = create_offer(self.conn, student_name="Alex Li", university="A", programme="MSc A")
        second = create_offer(self.conn, student_name="Alex Li", university="B", programme="MSc B")
        update_deposit(self.conn, first["id"], "paid")
        set_final_choice(self.conn, second["id"], True)
        set_final_choice(self.conn, second["id"], False)

        self.assertTrue(all(row["refund_needed"] == 0 for row in list_offers(self.conn)))


if __name__ == "__main__":
    unittest.main()
