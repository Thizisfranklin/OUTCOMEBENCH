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
