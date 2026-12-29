import csv
import json
import hashlib
import unittest
from pathlib import Path
from collections import Counter
from v2.infer import retrieve, LABELS

class Audit(unittest.TestCase):
    def test_split_and_retrieval(self):
        cases=json.loads(Path('v2/cases.json').read_text())
        self.assertEqual([c['id'] for c in cases],list(range(84)))
        self.assertEqual(Counter(c['flow'] for c in cases if c['split']=='test'),dict(Duplicate=20,Pending=20,Refund=20))
        self.assertEqual(len({c['record'] for c in cases[:60]}),60)
        self.assertFalse({q.strip().casefold() for q,f in json.loads(Path('v2/train.json').read_text())}
                         & {c['question'].strip().casefold() for c in cases})
        for name in ['small','phi','llama','q3']:
            for suffix in ['','_rag']:
                lines=Path('v2/'+name+suffix+'.jsonl').read_text().splitlines()
                for line,c in zip(lines,cases,strict=True):
                    r=json.loads(line)
                    self.assertEqual(r['id'],c['id'])
                    self.assertEqual(r['action'],LABELS.get(r['raw'],'invalid'))
                    self.assertEqual(r['policy'],retrieve(c['flow'],c['record']) if suffix else [])

    def test_dashboard(self):
        path=Path('v2/evaluation.csv')
        summary=json.loads(Path('v2/summary.json').read_text())
        self.assertEqual(summary['fingerprint'],hashlib.sha256(path.read_bytes()).hexdigest()[:16])
        with path.open() as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),960)
        self.assertEqual(len(summary['stats']),16)
        for g in summary['stats']:
            segment=[r for r in rows if r['model']==g['model'] and r['method']==g['method']]
            self.assertEqual(sorted(int(r['id']) for r in segment),list(range(60)))
            for k in ['matched','false_close','referred','modeled_minutes']:
                self.assertEqual(sum(int(r[k]) for r in segment),g[k])
            for r in segment:
                review=r['action'] in ['invalid','review']
                self.assertEqual(int(r['matched']),r['expected']==r['action'])
                self.assertEqual(int(r['false_close']),not review and not int(r['matched']))
                self.assertEqual(int(r['modeled_minutes']),6*review+15*int(r['false_close']))
