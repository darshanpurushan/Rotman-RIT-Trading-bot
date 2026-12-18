import unittest

from audit_events import summarize


class RequestedQuantityTests(unittest.TestCase):
    def test_invalid_sizes_cannot_distort_tiny_order_counts(self):
        for size in (True, -1, 0.5, "50", None, float("nan"), float("inf")):
            with self.subTest(size=size), self.assertRaisesRegex(ValueError, "requested"):
                summarize([{"event": "start"}, {"event": "child", "requested": size}])

    def test_legacy_and_boundary_sizes(self):
        rows = [{"event": "start"}, {"event": "child"}]
        rows.extend({"event": "child", "requested": n} for n in (0, 1, 100.0, 101))
        session, = summarize(rows)
        self.assertEqual(session["tiny_children"], 2)
        self.assertEqual(session["children"], 5)
