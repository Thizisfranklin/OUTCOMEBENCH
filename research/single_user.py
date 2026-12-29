"""Reproduce SQL results without opening a database socket, using postgres --single."""
import json
from pathlib import Path
from psycopg import sql

data=json.loads(Path('results/report.json').read_text())
for stmt in Path('research/schema.sql').read_text().split(';'):
    if stmt.strip():
        print(' '.join(stmt.split())+';')
for c in data['issues']:
    fields=['snapshot']+[c[k] for k in ('issue','family','flow','question','record','gold')]
    print('INSERT INTO ob_issue VALUES ('+','.join(sql.Literal(x).as_string() for x in fields)+') ON CONFLICT DO NOTHING;')
    values=['('+','.join(sql.Literal(x).as_string() for x in ('snapshot',c['issue'],i,p,a))+')' for i,t in enumerate(c['trials'])
            for p,a in zip(data['policies'],t['actions'])]
    print('INSERT INTO ob_decision VALUES '+','.join(values)+' ON CONFLICT DO NOTHING;')
print("SELECT policy,sum(trials),sum(matches),sum(reviews),sum(false_closes) FROM ob_metrics GROUP BY policy ORDER BY policy;")
