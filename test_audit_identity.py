import unittest

from audit_events import summarize


class AuditOrderIdentityTests(unittest.TestCase):
    def test_recovery_only_adds_increment_for_numeric_order_ids(self):
        for original, recovered in [(42.0, 42), ("42", 42.0), (42, "0042")]:
            with self.subTest(original=original, recovered=recovered):
                session, = summarize([
                    dict(event="start"),
                    dict(event="child", order_id=original, filled=5),
                    dict(event="pending_order_resolved", order_id=recovered, filled=8),
                ])
                self.assertEqual(session["confirmed_child_volume"], 8)

    def test_opaque_ids_remain_distinct(self):
        session, = summarize([
            dict(event="start"),
            dict(event="child", order_id="A42", filled=5),
            dict(event="child", order_id=42, filled=8),
        ])
        self.assertEqual(session["confirmed_child_volume"], 13)
