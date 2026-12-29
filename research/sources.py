"""Build aggregate context only. No narrative text or identifiers leave this process."""
import csv
import hashlib
import io
import json
import re
import sys
import zipfile
from pathlib import Path


def audit(archive, narrative, tau):
    with zipfile.ZipFile(archive) as z, z.open('complaints.csv') as source:
        from itertools import islice
        rows = islice(csv.DictReader(io.TextIOWrapper(source,encoding='utf8')),100000)
        official = [r['Issue'] for r in rows if 'credit card' in r['Product'].lower()]
    with open(narrative,encoding='utf8') as f:
        texts = {r['Consumer complaint narrative'].strip().lower() for r in csv.DictReader(f)
                 if r['Product']=='Credit card'} - {''}
    patterns = {
        'Repeated contact':r'\b(?:called|contacted|emailed|reached out)\b.{0,65}\b(?:again|multiple times|several times|repeatedly|numerous times)\b',
        'Refund':r'\brefund\w*',
        'Duplicate':r'\b(?:duplicate\w*|charged twice)\b',
        'Pending':r'\bpending\b',
    }
    counts={k:sum(bool(re.search(v,t,re.S)) for t in texts) for k,v in patterns.items()}
    tasks=json.loads(Path(tau).read_text())
    paths=[[x['name'] for x in t['evaluation_criteria']['actions'] or []] for t in tasks]
    transfers=[len(p) for p in paths if 'transfer_to_human_agents' in p]
    return dict(official_cards=len(official), narratives=len(texts),mentions=counts,
                tasks=len(tasks), transfer_paths=transfers,
                hashes=[hashlib.file_digest(open(p,'rb'),'sha256').hexdigest() for p in (archive,narrative,tau)])


if __name__=='__main__':
    Path('results/sources.json').write_text(json.dumps(audit(*sys.argv[1:]),indent=2))
