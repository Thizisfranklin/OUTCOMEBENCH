"""Replay immutable model responses, fit on development records, score grouped holdout."""
import hashlib
import json
import os
from pathlib import Path
import numpy as np
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression
from benchmark import lookup, guarded, baseline
from research.experiment import cases, LABELS

POLICIES=['All review','Intent only','Lookup','Guarded rules','Qwen','Qwen + checks','Risk router']


def miss(action,gold):
    return action not in ('review','invalid') and action!=gold


def effort(action,gold,direct=6,recovery=15):
    return direct if action in ('review','invalid') else recovery*miss(action,gold)


def features(c,a):
    return dict(workflow=c['flow'],prediction=a,lookup_agrees=int(a==lookup(c['flow'],c['record'])),
                length=len(c['record']), conflict=int('conflicting' in c['record']))


def evaluate():
    issues=list(cases())
    logs=list(map(json.loads,Path('results/model.jsonl').read_text().splitlines()))
    assert [(r['issue'],r['trial']) for r in logs]==[(i,j) for i in range(120) for j in range(5)]
    assert all(LABELS.get(r['raw'],'invalid')==r['action'] for r in logs)
    auto=[r for r in logs if r['action'] not in ('review','invalid')]
    train=[r for r in auto if r['issue']<60]
    vec=DictVectorizer()
    X=vec.fit_transform([features(issues[r['issue']],r['action']) for r in train])
    target=[miss(r['action'],issues[r['issue']]['gold']) for r in train]
    clf=LogisticRegression(max_iter=1000).fit(X,target)
    for c in issues:
        c['trials']=[]
    for r in logs:
        c=issues[r['issue']]
        flow,record,a=c['flow'],c['record'],r['action']
        prior=guarded(flow,record)
        risk=float(clf.predict_proba(vec.transform([features(c,a)]))[0,1])
        checked='review' if prior=='review' else a
        route='review' if checked not in ('review','invalid') and risk>6/15 else checked
        decisions=[ 'review',baseline(flow,record),lookup(flow,record),prior,a,checked,route ]
        c['trials'].append(dict(actions=decisions,risk=None if a in ('invalid','review') else round(risk,5)))
    test=issues[60:]
    costs=np.array([[[effort(a,c['gold'])*.5 for a in t['actions']] for t in c['trials']]
                    for c in test]).reshape(12,25,-1).mean(axis=1)
    delta=costs[:,5]-costs[:,4]
    boot=np.random.default_rng(17).choice(delta,(10000,12)).mean(axis=1)
    test_auto=[r for r in auto if r['issue']>=60]
    y=[miss(r['action'],issues[r['issue']]['gold']) for r in test_auto]
    p=[issues[r['issue']]['trials'][r['trial']]['risk'] for r in test_auto]
    stats=dict(delta=float(delta.mean()),ci=np.percentile(boot,[2.5,97.5]).tolist(),
               tokens=sum(r['tokens'] for r in logs),p95=float(np.percentile([r['ms'] for r in logs],95)),
               invalid=sum(r['action']=='invalid' for r in logs[300:]),
               stable=sum(len({t['actions'][4] for t in c['trials']})==1 for c in test),
               brier=float(np.mean((np.array(y)-p)**2)),constant=float(np.mean((np.array(y)-np.mean(target))**2)),
               n_auto=len(y))
    return dict(policies=POLICIES,issues=issues,stats=stats,sources=json.loads(Path('results/sources.json').read_text()))


def warehouse(data,dsn):
    import psycopg
    key=hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()
    with psycopg.connect(dsn) as conn, conn.cursor() as cur:
        cur.execute(Path('research/schema.sql').read_text())
        cur.executemany('INSERT INTO ob_issue VALUES (%s,%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING',
                        [(key,*[c[k] for k in ('issue','family','flow','question','record','gold')]) for c in data['issues']])
        cur.executemany('INSERT INTO ob_decision VALUES (%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING',
                        [(key,c['issue'],i,p,a) for c in data['issues'] for i,t in enumerate(c['trials'])
                         for p,a in zip(POLICIES,t['actions'])])
        cur.execute('SELECT policy,sum(trials),sum(matches),sum(reviews),sum(false_closes) FROM ob_metrics WHERE run_id=%s GROUP BY policy ORDER BY policy',(key,))
        return {row[0]:list(map(int,row[1:])) for row in cur.fetchall()}


if __name__=='__main__':
    data=evaluate()
    print(data['stats'])
    if os.getenv('DATABASE_URL'):
        print(warehouse(data,os.environ['DATABASE_URL']))
    Path('results/report.json').write_text(json.dumps(data,ensure_ascii=True,separators=(',',':')))
