import json
import unittest
from pathlib import Path
from unittest.mock import patch
import benchmark as b


class Pilot(unittest.TestCase):
    def test_pairing(self):
        rows = b.run()
        self.assertEqual(len(rows), 48)
        for i in range(1, 13):
            self.assertEqual(len({r['policy'] for r in rows if r['id']==i}), 4)

    def test_source_counts(self):
        data = json.loads(Path('data/questions.json').read_text())
        self.assertEqual([len(v) for v in data.values()], [40]*3)

    def test_priority(self):
        self.assertEqual(b.guarded('Refund', 'conflicting ledger, credit posted'), 'review')
        self.assertEqual(b.guarded('Duplicate', 'investigation open'), 'case update')

    def test_regression(self):
        for name, count in [('Intent only',3), ('Guarded lookup',12), ('Record lookup',10)]:
            self.assertEqual(sum(r['action']==r['gold'] for r in b.run() if r['policy']==name),count)

    @patch('benchmark.urllib.request.urlopen')
    def test_reject_bad_label(self, mock):
        mock.return_value.__enter__.return_value.read.return_value = b'{"response":"maybe"}'
        self.assertEqual(b.local_model('fake','question','Refund','credit posted'), 'invalid')

    def test_snapshot(self):
        self.assertEqual(json.loads(Path('docs/results.json').read_text()), b.run())
