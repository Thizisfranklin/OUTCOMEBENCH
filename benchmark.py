"""Run a matched routing experiment from the repository root."""
import argparse
import json
import sqlite3
import urllib.request
from pathlib import Path

# Gold labels are separate from the inputs passed to each policy.
CASES = [
    ("Duplicate", "one posted, one pending", "pending"),
    ("Duplicate", "two posted, same receipt", "review"),
    ("Duplicate", "one posted, one reversed", "reversed"),
    ("Duplicate", "two posted, investigation open", "case update"),
    ("Pending", "authorization active", "pending"),
    ("Pending", "authorization expired, released", "released"),
    ("Pending", "authorization overdue", "review"),
    ("Pending", "authorization active, conflicting ledger", "review"),
    ("Refund", "credit processing", "processing"),
    ("Refund", "credit posted", "posted"),
    ("Refund", "credit overdue", "review"),
    ("Refund", "credit processing, conflicting ledger", "review"),
]
ACTIONS = sorted({c[2] for c in CASES})
RULES = """Choose one routing action. Refer overdue, conflicting or duplicate posted
charges for review unless an investigation is already open (case update).
Report active authorizations or pending holds as pending, expired holds as released,
reversals as reversed, and refund credits as posted or processing per record."""


def baseline(flow, record):
    return {"Duplicate": "pending", "Pending": "pending", "Refund": "processing"}[flow]


def lookup(flow, record):
    for signal, action in [('investigation', 'case update'), ('reversed', 'reversed'),
                           ('released', 'released'), ('active', 'pending'),
                           ('processing', 'processing'), ('credit posted', 'posted')]:
        if signal in record:
            return action
    return 'pending' if 'pending' in record else 'review'


def guarded(flow, record):
    if 'conflicting' in record or 'overdue' in record:
        return 'review'
    return lookup(flow, record)


def local_model(model, question, flow, record):
    prompt = f"{RULES}\nAllowed: {ACTIONS}. Return only one label.\n{question}\n{flow}: {record}"
    body = dict(model=model, prompt=prompt, stream=False, options={"temperature": 0})
    req = urllib.request.Request("http://localhost:11434/api/generate",
                                 json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as response:
        answer = json.load(response)['response'].strip().lower()
    return answer if answer in ACTIONS else 'invalid'


def run(model=None):
    data = json.loads(Path('data/questions.json').read_text())
    prompts = {'Duplicate': data['transaction_charged_twice'][10],
               'Pending': data['pending_card_payment'][6],
               'Refund': data['refund_not_showing_up'][0]}
    policies = {'Always review': lambda f, r: 'review', 'Intent only': baseline,
                'Record lookup': lookup, 'Guarded lookup': guarded}
    rows = []
    for i, (flow, record, gold) in enumerate(CASES, 1):
        q = prompts[flow]
        answers = {name: fn(flow, record) for name, fn in policies.items()}
        if model:
            answers['Local model'] = local_model(model, q, flow, record)
        for name, action in answers.items():
            rows.append(dict(id=i, flow=flow, question=q, record=record, gold=gold,
                             policy=name, action=action, model=model if name=='Local model' else None))
    return rows


def build(rows):
    db = sqlite3.connect(':memory:')
    db.execute('CREATE TABLE runs(id, flow, question, record, gold, policy, action, model, PRIMARY KEY(id,policy))')
    db.executemany('INSERT INTO runs VALUES (:id,:flow,:question,:record,:gold,:policy,:action,:model)', rows)
    for row in db.execute(Path('metrics.sql').read_text()):
        print(*row)
    payload = json.dumps(rows, indent=2)
    Path('docs/results.json').write_text(payload)
    template = Path('dashboard.html').read_text()
    Path('docs/index.html').write_text(template.replace('/*DATA*/[]', payload.replace('<', r'\u003c')))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--model', help='Optional installed Ollama model tag')
    build(run(parser.parse_args().model))
