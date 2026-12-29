"""Matched payment-routing tasks. Gold labels never enter a model prompt."""
import json
from pathlib import Path
from benchmark import CASES, RULES, ACTIONS

EXTRA = [
    ('Duplicate','same receipt captured twice, no open case','review'),
    ('Duplicate','one settled, second hold pending','pending'),
    ('Duplicate','one posted, matching entry reversed','reversed'),
    ('Duplicate','investigation open for matching captures','case update'),
    ('Pending','hold expired and funds released','released'),
    ('Pending','authorization active, confirmation awaited','pending'),
    ('Pending','authorization active but overdue','review'),
    ('Pending','authorization active, ledger unavailable','review'),
    ('Refund','credit posted yesterday','posted'),
    ('Refund','merchant credit processing normally','processing'),
    ('Refund','credit processing beyond deadline','review'),
    ('Refund','credit posted, conflicting ledger','review'),
]
IDS = {'Duplicate':[5,10,11,17,21], 'Pending':[0,1,2,4,12], 'Refund':[0,1,4,11,13]}
LABELS = dict(zip('ABCDEFG', ACTIONS))
PROMPT = (RULES+' Escalate unavailable ledgers and missed deadlines for review. '
          'Use one letter only. '+str(LABELS))


def cases():
    data = json.loads(Path('data/questions.json').read_text())
    categories = dict(zip(IDS, ['transaction_charged_twice','pending_card_payment','refund_not_showing_up']))
    for family, (flow, record, gold) in enumerate(CASES + EXTRA):
        for variant, index in enumerate(IDS[flow]):
            yield dict(issue=family*5+variant, family=family, flow=flow, record=record,
                       question=data[categories[flow]][index], gold=gold)


def predict(model, case, trial):
    from time import perf_counter
    query = f"{case['flow']} | {case['question']} | Ledger: {case['record']}"
    prompt = f"<|im_start|>system\n{PROMPT}<|im_end|>\n<|im_start|>user\n{query}<|im_end|>\n<|im_start|>assistant\n"
    seed = 401+trial+case['issue']*5
    start = perf_counter()
    answer = model(prompt, max_tokens=3, seed=seed, temperature=.4, stop=['\n','<|im_end|>'])
    raw = answer['choices'][0]['text'].strip()
    return dict(issue=case['issue'], trial=trial, raw=raw, seed=seed,
                action=LABELS.get(raw,'invalid'), tokens=answer['usage']['total_tokens'],
                ms=round(1000*(perf_counter()-start)))


if __name__ == '__main__':
    import sys, hashlib
    from llama_cpp import Llama
    path=Path(sys.argv[1])
    if hashlib.file_digest(path.open('rb'),'sha256').hexdigest() != '74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db':
        raise ValueError('Unexpected GGUF digest')
    model=Llama(model_path=str(path),n_ctx=512,n_threads=5,n_threads_batch=5,verbose=False)
    dest=Path('results/model.jsonl')
    with dest.with_suffix('.tmp').open('w') as out:
        for case in cases():
            for trial in range(5):
                print(json.dumps(predict(model,case,trial)),file=out,flush=True)
    dest.with_suffix('.tmp').replace(dest)
