import tempfile
import unittest
from pathlib import Path
from audit_events import read_events, summarize


class DuplicateAuditKeysTests(unittest.TestCase):
    def test_duplicate_keys_cannot_silently_change_audit_results(self):
        records = [
            '{"event":"child","filled":100,"filled":0}',
            '{"event":"child","event":"ignored","filled":100}',
            '{"event":"decision","tender":{"tender_id":1,"tender_id":2}}',
        ]
        for record in records:
            with self.subTest(record=record), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / 'events.jsonl'
                path.write_text('\ufeff\n{"event":"start"}\n\n' + record + '\n')
                with self.assertRaisesRegex(ValueError, 'Duplicate JSON key on line 4'):
                    summarize(read_events(path))

    def test_same_keys_in_separate_objects_are_valid(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'events.jsonl'
            path.write_text('{"event":"start"}\n{"event":"child","filled":100}\n{"event":"child","filled":20}\n')
            session, = summarize(read_events(path))
            self.assertEqual(session['confirmed_child_volume'], 120)
