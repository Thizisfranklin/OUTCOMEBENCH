import unittest
from fastapi.testclient import TestClient
from research.api import app, DATA
from research.evaluate import evaluate, miss, effort

client=TestClient(app)


class Research(unittest.TestCase):
    def test_replay(self):
        d=evaluate()
        self.assertEqual(d['issues'],DATA['issues'])
        self.assertAlmostEqual(d['stats']['delta'],-.84)
        self.assertEqual(d['stats']['invalid'],22)

    def test_separation(self):
        rows=DATA['issues']
        self.assertFalse({x['record'] for x in rows[:60]} & {x['record'] for x in rows[60:]})
        self.assertNotIn('gold',client.get('/api/ledger/61').json())

    def test_cost(self):
        self.assertFalse(miss('invalid','posted'))
        self.assertEqual(effort('invalid','posted'),6)
        self.assertEqual(effort('pending','review'),15)
        self.assertEqual(effort('posted','posted'),0)

    def test_routes(self):
        self.assertEqual(client.get('/api/ledger/-1').status_code,404)
        self.assertEqual(client.post('/api/replay',json={'issue':120,'trial':0}).status_code,422)
        self.assertEqual(client.post('/api/replay',json={'issue':60,'trial':0,'policy':'Intent only'}).json()['events'][-1],'correction queued')
        self.assertTrue(client.get('/api/health').json()['alerts'])
        self.assertEqual(len(client.get('/api/report').json()['issues']),120)

    def test_handoff_summary(self):
        import tempfile
        from research.handoffs import summarize
        with tempfile.NamedTemporaryFile(mode='w') as f:
            print('issue,arm,ms,answer',file=f)
            for i in range(60,120,5):
                arm='minimal' if i%10 else 'evidence'
                print(i,arm,1200,DATA['issues'][i]['gold'],sep=',',file=f)
            f.flush()
            self.assertEqual(summarize(f.name)['minimal']['correct'],6)

    def test_postgres(self):
        import os
        if not os.getenv('DATABASE_URL'):
            self.skipTest('requires database socket')
        from research.evaluate import warehouse
        for _ in range(2):
            self.assertEqual(warehouse(DATA,os.environ['DATABASE_URL'])['Qwen'],[300,37,77,213])

    def test_candidate_gate(self):
        comparison=client.get('/api/comparison').json()
        self.assertEqual(comparison['Qwen constrained']['candidate']['invalid'],0)
        self.assertEqual(comparison['Qwen constrained']['candidate']['false_close'],235)
        self.assertEqual(comparison['Qwen constrained']['recommendation'],'hold')

    def test_business_export(self):
        import csv
        import io
        rows=list(csv.DictReader(io.StringIO(client.get('/api/decisions.csv').text)))
        self.assertEqual(len(rows),3000)
        self.assertEqual(len({r['policy'] for r in rows}),10)
        self.assertEqual(sum(int(r['review']) for r in rows if r['policy']=='Risk router'),290)

    def test_mixed_seed_rejected(self):
        import tempfile, json
        from pathlib import Path
        from research.operations import batch
        with tempfile.NamedTemporaryFile(mode='w') as f:
            rows=list(map(json.loads,Path('results/constrained.jsonl').read_text().splitlines()))
            rows[0]['seed']=1
            f.write('\n'.join(map(json.dumps,rows)))
            f.flush()
            with self.assertRaises(ValueError):
                batch(DATA, f.name)

    def test_policy_matrix(self):
        import json
        from pathlib import Path
        from research.triage import Evidence,triage
        rows=json.loads(Path('results/triage.json').read_text())
        self.assertEqual(len(rows),252)
        for row in rows:
            evidence=Evidence(**row['evidence'])
            self.assertEqual(triage(evidence),row)
            if evidence.ledger!='consistent' or evidence.overdue or evidence.status=='unknown':
                self.assertEqual(row['action'],'review')

    def test_triage(self):
        sample=dict(workflow='Refund',status='processing',ledger='consistent',overdue=False,investigation=False)
        self.assertEqual(client.post('/api/triage',json=sample).json()['action'],'processing')
        sample['ledger']='unavailable'
        self.assertEqual(client.post('/api/triage',json=sample).json()['action'],'review')
        sample['extra']='unrecognized'
        self.assertEqual(client.post('/api/triage',json=sample).status_code,422)

    def test_revised_replay(self):
        q={'issue':110,'trial':0,'policy':'Qwen + examples'}
        self.assertEqual(client.post('/api/replay',json=q).json()['events'][-1],'correction queued')
        self.assertEqual(client.post('/api/replay',json=dict(q,issue=59)).status_code,422)
