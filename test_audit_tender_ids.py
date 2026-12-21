import unittest

from audit_events import summarize


class DecisionTenderTests(unittest.TestCase):
    def test_mixed_tender_ids_keep_original_types_and_deduplicate(self):
        rows = [{"event": "start"}]
        rows.extend({"event": "decision", "tender": {"tender_id": key}}
                    for key in ("B", 10, "2", 2, "A", 10, "B"))
        session, = summarize(rows)
        self.assertEqual(session["decision_tenders"], [2, 10, "2", "A", "B"])
