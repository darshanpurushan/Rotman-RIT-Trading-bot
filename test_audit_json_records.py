import json
import tempfile
import unittest
from pathlib import Path

from audit_events import read_events, summarize


class AuditJsonRecordTests(unittest.TestCase):
    def test_non_object_records_report_physical_line_number(self):
        for value in (None, [], 1, True, "event"):
            with self.subTest(value=value), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "events.jsonl"
                path.write_text('\n{"event":"start"}\n' + json.dumps(value) + '\n')
                with self.assertRaisesRegex(ValueError, "JSON object on line 3"):
                    summarize(read_events(path))

    def test_bom_blank_lines_and_valid_events_remain_supported(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            path.write_text('\ufeff\n{"event":"start"}\n\n{"event":"child","filled":5}\n')
            session, = summarize(read_events(path))
            self.assertEqual(session["confirmed_child_volume"], 5)

    def test_invalid_json_retains_line_number(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            path.write_text('\n{invalid}\n')
            with self.assertRaisesRegex(ValueError, "Invalid JSON on line 2"):
                list(read_events(path))

    def test_nonfinite_numbers_report_physical_line_even_when_nested(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            for token in ("NaN", "Infinity", "-Infinity", "1e400", "-1e400"):
                with self.subTest(token=token):
                    path.write_text('\n{"event":"start","data":[' + token + ']}\n')
                    with self.assertRaisesRegex(ValueError, "Nonfinite JSON number on line 2"):
                        list(read_events(path))

    def test_finite_exponents_and_quoted_tokens_are_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            path.write_text('{"price":1.5e2,"label":"NaN"}\n')
            self.assertEqual(list(read_events(path)), [{"price": 150.0, "label": "NaN"}])
