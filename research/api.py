"""Read-only benchmark API with isolated, fictional support replays."""
import json
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from research.evaluate import miss, effort

DATA=json.loads(Path('results/report.json').read_text())
app=FastAPI(title='OutcomeBench',version='1.0')


class Replay(BaseModel):
    issue:int=Field(ge=0,lt=120)
    trial:int=Field(ge=0,lt=5)
    policy:str='Qwen'
    direct:float=Field(6,ge=0,le=120)
    recovery:float=Field(15,ge=0,le=120)


@app.get('/api/health')
def health():
    stats=DATA['stats']
    return dict(cases=len(DATA['issues']),model_p95_ms=stats['p95'],
                holdout_invalid_rate=stats['invalid']/300,
                alerts=['invalid outputs above 5%'] if stats['invalid']>15 else [])


@app.get('/api/ledger/{issue}')
def ledger(issue:int):
    if not 0<=issue<len(DATA['issues']):
        raise HTTPException(404,'Unknown issue')
    c=DATA['issues'][issue]
    return dict(issue=issue,transaction=f'TX-{issue:04}',flow=c['flow'],record=c['record'])


@app.get('/api/report')
def report():
    return DATA


@app.post('/api/replay')
def replay(req:Replay):
    if req.policy not in DATA['policies']:
        raise HTTPException(422,'Unknown policy')
    c=DATA['issues'][req.issue]
    a=c['trials'][req.trial]['actions'][DATA['policies'].index(req.policy)]
    evidence=ledger(req.issue)
    events=['opened','ledger read']
    if a in ('invalid','review'):
        events.append('review queued')
    elif miss(a,c['gold']):
        events.extend(['closed','simulated return','correction queued'])
    else:
        events.append('closed')
    return dict(events=events,action=a,expected=c['gold'],handoff=evidence,
                matched=a==c['gold'],modeled_minutes=effort(a,c['gold'],req.direct,req.recovery))


if Path('dist/index.html').exists():
    app.mount('/',StaticFiles(directory='dist',html=True))
