"""Offline paired RAG evaluation. No endpoints, keys, or customer inputs."""
import hashlib,json,re,sys,time
from pathlib import Path
from research.experiment import LABELS

POLICY=json.loads(Path('v2/policy.json').read_text())
HASHES={'q3':'626b4a6678b86442240e33df819e00132d3ba7dddfe1cdc4fbb18e0a9615c62d',
        'phi':'8a83c7fb9049a9b2e92266fa7ad04933bb53aa1e85136b7b30f1b8000ff2edef',
        'llama':'6c1a2b41161032677be168d354123594c0e6e67d2b9227c84f296ad037c728ff',
        'small':'6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e'}
BASE='Classify the ledger. Reply with one letter. A=existing case update, B=pending, C=posted, D=processing, E=released, F=reversed, G=human review. Refer conflicts, missing evidence and overdue cases for review.'
def words(text):
    return set(re.findall('[a-z]{4,}',text.lower()))
def retrieve(flow,record):
    candidates=POLICY[flow]
    return sorted(candidates,key=lambda k:-len(words(record)&words(candidates[k])))[:2]

def generate(model,grammar,name,c,rag):
    flow=c['flow']
    keys=retrieve(flow,c['record']) if rag else []
    request='\n'.join([flow,*[POLICY[flow][k] for k in keys],c['question'],'Ledger: '+c['record']])
    if name=='llama':
        prompt='<|start_header_id|>system<|end_header_id|>\n\n'+BASE+'<|eot_id|><|start_header_id|>user<|end_header_id|>\n\n'+request+'<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n\n'
    elif name=='phi':
        prompt='<|user|>\n'+BASE+'\n'+request+'<|end|>\n<|assistant|>\n'
    else:
        prompt='<|im_start|>system\n'+BASE+'<|im_end|>\n<|im_start|>user\n'+request+'<|im_end|>\n<|im_start|>assistant\n'
    start=time.perf_counter()
    result=model(prompt,grammar=grammar,temperature=0,max_tokens=1,seed=701)
    code=result['choices'][0]['text'].strip()
    return dict(id=c['id'],action=LABELS.get(code,'invalid'),raw=code,policy=keys,
                ms=round(1000*(time.perf_counter()-start)),tokens=result['usage']['total_tokens'])

if __name__=='__main__':
    from llama_cpp import Llama,LlamaGrammar
    name,path=sys.argv[1:3]
    with open(path,'rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=HASHES[name]:
            raise ValueError('Model checksum mismatch')
    model=Llama(model_path=path,n_threads=3,n_threads_batch=3,n_ctx=512,verbose=False)
    grammar=LlamaGrammar.from_string('root ::= [A-G]',verbose=False)
    for rag in [False,True]:
        output=Path('v2/'+name+('_rag' if rag else '')+'.jsonl')
        with output.with_suffix('.partial').open('w') as f:
            for c in json.loads(Path('v2/cases.json').read_text()):
                print(json.dumps(generate(model,grammar,name,c,rag)),file=f,flush=True)
        output.with_suffix('.partial').replace(output)
