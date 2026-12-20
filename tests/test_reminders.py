import unittest
from datetime import date

from offerflow.reminders import due_reminders


class ReminderTest(unittest.TestCase):
    def test_7_3_1_reminders_and_tbc(self):
        offers = [
            {
                "id": 1,
                "student_name": "Alex",
                "university": "A",
                "programme": "MSc",
                "accept_deadline": "2026-12-27",
                "acceptance_status": "pending",
                "deposit_deadline": "2026-12-23",
                "deposit_status": "pending",
            },
            {
                "id": 2,
                "student_name": "Bo",
                "university": "B",
                "programme": "MA",
                "accept_deadline": None,
                "acceptance_status": "unknown",
                "deposit_deadline": "TBC",
                "deposit_status": "unknown",
            },
        ]
        reminders = due_reminders(offers, today=date(2026, 12, 20))
        self.assertEqual({r["days_remaining"] for r in reminders}, {7, 3})
        self.assertEqual(len(reminders), 2)

    def test_completed_item_does_not_remind(self):
        offers = [{
            "id": 1,
            "student_name": "Alex",
            "university": "A",
            "programme": "MSc",
            "accept_deadline": "2026-12-21",
            "acceptance_status": "accepted",
            "deposit_deadline": "2026-12-21",
            "deposit_status": "paid",
        }]
        self.assertEqual(due_reminders(offers, today=date(2026, 12, 20)), [])


if __name__ == "__main__":
    unittest.main()
