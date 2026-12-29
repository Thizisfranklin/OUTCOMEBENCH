"""Exploratory follow-up on the already inspected cases. No confirmatory claims."""
from pathlib import Path
import hashlib
import json
import sys
import time
from llama_cpp import Llama, LlamaGrammar
from research.experiment import CASES, LABELS, RULES, cases
from research.challenger import MODELS

CHOICES={'Refund':'CDG','Pending':'BEG','Duplicate':'ABFG'}


def generate(model,c,trial,grammars):
    flow=c['flow']
    alphabet=CHOICES[flow]
    options='\n'.join(f'{k} = {LABELS[k]}' for k in alphabet)
    examples='\n'.join(f'{record} -> {next(k for k,v in LABELS.items() if v==gold)}'
                       for domain,record,gold in CASES if domain==flow)
    prompt=(f'<|im_start|>system\n{RULES} Unavailable evidence or missed deadlines require review. '
            f'Reply with one letter.\n{options}\nExamples:\n{examples}<|im_end|>\n'
            f'<|im_start|>user\n{c["question"]}\n{c["record"]} -><|im_end|>\n<|im_start|>assistant\n')
    seed=401+c['issue']*5+trial
    start=time.perf_counter()
    response=model(prompt,temperature=.4,max_tokens=3,seed=seed,grammar=grammars[flow])
    raw=response['choices'][0]['text'].strip()
    return dict(issue=c['issue'],trial=trial,seed=seed,raw=raw,action=LABELS.get(raw,'invalid'),
                tokens=response['usage']['total_tokens'],ms=round(1000*(time.perf_counter()-start)))


if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==MODELS['larger']
    model=Llama(model_path=sys.argv[1],n_threads=5,n_threads_batch=5,n_ctx=512,verbose=False)
    grammars={k:LlamaGrammar.from_string(f'root ::= [{chars}]',verbose=False) for k,chars in CHOICES.items()}
    out=Path(sys.argv[2])
    with out.with_suffix('.partial').open('w') as f:
        for c in cases():
            if c['family']>=12:
                for trial in range(5):
                    print(json.dumps(generate(model,c,trial,grammars)),file=f,flush=True)
    out.with_suffix('.partial').replace(out)
