import tempfile
import unittest
from datetime import date
from pathlib import Path

from recruiter_followup import database as db
from recruiter_followup.logic import follow_up_draft, reminder_status, validate_candidate


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "test.sqlite"
        db.initialize_db(self.db, seed=False)

    def tearDown(self):
        self.temp.cleanup()

    def test_candidate_crud_search_and_filter(self):
        cid = db.add_candidate("Test Candidate", "candidate@example.com", "Engineer", "Applied", self.db)
        self.assertEqual(db.get_candidate(cid, self.db)["name"], "Test Candidate")
        self.assertEqual(len(db.list_candidates(self.db, query="test candidate", stage="Applied")), 1)
        db.update_candidate(cid, "Test Candidate", "candidate@example.com", "Senior Engineer", "Screened", self.db)
        self.assertEqual(db.get_candidate(cid, self.db)["stage"], "Screened")
        db.delete_candidate(cid, self.db)
        self.assertIsNone(db.get_candidate(cid, self.db))

    def test_reminder_lifecycle_and_cascade(self):
        cid = db.add_candidate("Test Candidate", "", "Engineer", "Applied", self.db)
        rid = db.add_reminder(cid, "2020-01-01", "Check in", self.db)
        self.assertEqual(db.list_reminders(self.db)[0]["note"], "Check in")
        db.mark_reminder_complete(rid, db_path=self.db)
        self.assertEqual(db.list_reminders(self.db)[0]["completed"], 1)
        db.delete_candidate(cid, self.db)
        self.assertEqual(db.list_reminders(self.db), [])

    def test_validation_and_personalized_draft(self):
        with self.assertRaises(ValueError):
            validate_candidate("", "", "Engineer", "Applied")
        draft = follow_up_draft("Test Candidate", "Engineer", "Interviewed")
        self.assertIn("Hi Test Candidate", draft)
        self.assertIn("Engineer", draft)

    def test_reminder_status(self):
        today = date(2025, 4, 4)
        self.assertEqual(reminder_status("2025-04-03", False, today), "Overdue")
        self.assertEqual(reminder_status("2025-04-04", False, today), "Today")
        self.assertEqual(reminder_status("2025-04-05", False, today), "Upcoming")
        self.assertEqual(reminder_status("2020-01-01", True, today), "Completed")

    def test_samples_do_not_return_after_candidates_are_deleted(self):
        db.initialize_db(self.db, seed=True)
        seeded = db.list_candidates(self.db)
        self.assertGreater(len(seeded), 0)
        for candidate in seeded:
            db.delete_candidate(candidate["id"], self.db)
        db.initialize_db(self.db, seed=True)
        self.assertEqual(db.list_candidates(self.db), [])


if __name__ == "__main__":
    unittest.main()
