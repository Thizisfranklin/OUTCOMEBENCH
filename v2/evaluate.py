"""Evaluate the frozen split and compare learned error scores. Run with --track for MLflow."""
import collections,csv,hashlib,json,sys
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss
from xgboost import XGBClassifier
from v2.infer import LABELS, retrieve

NAMES={'small':'Qwen 1.5B','q3':'Qwen 3B','phi':'Phi-3 Mini','llama':'Llama 3.2 3B'}
def read(path):
    return json.loads(Path('v2/'+path+'.json').read_text())

def features(r):
    text=r['record'].lower()
    return [int(r['flow']==f) for f in ('Pending','Refund')]+[int(r['action']==a) for a in LABELS.values()]+[
        int(any(k in text for k in ('overdue','conflict','unavailable','missing','deadline','expired','beyond','elapsed','disagree','unknown','failed'))),
        int('open' in text or 'investigation' in text),int(r['action']==r['plain']),len(text)/60]

def decision(r,action):
    review=action in ('review','invalid')
    error=not review and action!=r['gold']
    return dict(id=r['id'],flow=r['flow'],expected=r['gold'],action=action,matched=int(action==r['gold']),
                referred=int(review),false_close=int(error),modeled_minutes=6*int(review)+15*int(error))

def evaluate():
    cases=read('cases')
    raw=[]
    for model in NAMES:
        for rag in (False,True):
            path=Path('v2/'+model+('_rag' if rag else '')+'.jsonl')
            log=list(map(json.loads,path.read_text().splitlines()))
            assert [r['id'] for r in log]==list(range(84))
            if not rag:
                plain=log
            for c,r,b in zip(cases,log,plain,strict=True):
                assert r['policy']==(retrieve(c['flow'],c['record']) if rag else [])
                assert r['action']==LABELS.get(r['raw'],'invalid')
                raw.append(dict(**c,model=model,rag=rag,plain=b['action'],**{k:v for k,v in r.items() if k!='id'}))
    train=[r for r in raw if r['split']=='development' and r['rag'] and r['action'] not in ('review','invalid')]
    test=[r for r in raw if r['split']=='test']
    auto=[r for r in test if r['rag'] and r['action'] not in ('review','invalid')]
    models={'Logistic':LogisticRegression(max_iter=500),'XGBoost':XGBClassifier(n_estimators=25,max_depth=2,learning_rate=.08,random_state=42,n_jobs=1)}
    losses={}
    for name,model in models.items():
        model.fit(np.array(list(map(features,train))),[int(r['action']!=r['gold']) for r in train])
        p=model.predict_proba(np.array(list(map(features,auto))))[:,1]
        losses[name]=brier_score_loss([int(r['action']!=r['gold']) for r in auto],p)
        for r,score in zip(auto,p):
            r[name]=round(float(score),6)
    mean=np.mean([r['action']!=r['gold'] for r in train])
    losses['Constant']=float(np.mean([(int(r['action']!=r['gold'])-mean)**2 for r in auto]))
    rows=[]
    for r in test:
        for rule in (['Retrieval','Logistic','XGBoost'] if r['rag'] else ['Direct']):
            override=rule in models and r.get(rule,0)>.4
            a='review' if override else r['action']
            rows.append(dict(model=NAMES[r['model']],method=rule,**decision(r,a),risk=r.get(rule,''),policy=' '.join(r['policy']),ms=r['ms']))
    assert len(rows)==960
    with open('v2/evaluation.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    stats=[]
    for m in NAMES.values():
        for method in ['Direct','Retrieval','Logistic','XGBoost']:
            group=[r for r in rows if r['model']==m and r['method']==method]
            stats.append(dict(model=m,method=method,**{k:sum(r[k] for r in group) for k in ['matched','referred','false_close','modeled_minutes']}))
    return dict(stats=stats,brier=losses,train=len(train),test=len(auto),classifier=read('classification'),
                fingerprint=hashlib.sha256(Path('v2/evaluation.csv').read_bytes()).hexdigest()[:16])

def track(data):
    import mlflow
    mlflow.set_tracking_uri('sqlite:///mlflow.db')
    mlflow.set_experiment('OutcomeBench V2')
    logs=[]
    for row in data['stats']:
        with mlflow.start_run(run_name=row['model']+' | '+row['method']) as run:
            mlflow.log_params({k:row[k] for k in ['model','method']})
            mlflow.log_param('evaluation',data['fingerprint'])
            mlflow.log_metrics({k:float(v) for k,v in row.items() if k not in ['model','method']})
            logs.append(dict(run_id=run.info.run_id,**row))
    Path('v2/mlflow-runs.json').write_text(json.dumps(logs,indent=2))

if __name__=='__main__':
    d=evaluate()
    Path('v2/summary.json').write_text(json.dumps(d,indent=2,default=float))
    print(d)
    if '--track' in sys.argv:
        track(d)
