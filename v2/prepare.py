import csv,json
from pathlib import Path
from research.experiment import IDS
from benchmark import CASES

CATEGORIES={'transaction_charged_twice':'Duplicate','pending_card_payment':'Pending','refund_not_showing_up':'Refund'}
def prepare(path):
    all_questions=json.loads(Path('data/questions.json').read_text())
    seen={q.strip().casefold() for v in all_questions.values() for q in v}
    train=[]
    with open(path) as f:
        for r in csv.DictReader(f):
            q=r['text'].strip()
            flow=CATEGORIES.get(r['category'].lower())
            if flow and q.casefold() not in seen:
                seen.add(q.casefold())
                train.append([q,flow])
    Path('v2/train.json').write_text(json.dumps(train,indent=1))
    from research.experiment import EXTRA
    new=[line.split('\t') for line in Path('v2/records.tsv').read_text().splitlines()]
    pool={f:[q for j,q in enumerate(all_questions[k]) if j not in IDS[f]] for k,f in CATEGORIES.items()}
    entries=[]
    for i,(flow,gold,text) in enumerate(new):
        question=pool[flow].pop(0)
        entries.append(dict(id=i,flow=flow,question=question,record=text,gold=gold,split='test'))
    for flow,text,gold in CASES+EXTRA:
        entries.append(dict(id=len(entries),flow=flow,question=pool[flow].pop(0),record=text,gold=gold,split='development'))
    Path('v2/cases.json').write_text(json.dumps(entries,indent=2))

if __name__=='__main__':
    import sys
    prepare(sys.argv[1])
