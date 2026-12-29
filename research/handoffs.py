"""Summarize anonymous, complete reviewer sessions exported by the UI."""
import csv
import statistics
import sys
from research.experiment import cases


def summarize(path):
    with open(path, encoding='utf8') as f:
        rows=list(csv.DictReader(f))
    catalog=list(cases())
    ids=[int(r['issue']) for r in rows]
    if len(ids)!=12 or {i//5 for i in ids}!=set(range(12,24)):
        raise ValueError('Use one complete session per file')
    out={}
    for arm in ('minimal','evidence'):
        selected=[r for r in rows if r['arm']==arm]
        if len(selected)!=6 or any(int(r['ms'])<=0 for r in selected):
            raise ValueError('Invalid assignment or timing')
        seconds=[int(r['ms'])/1000 for r in selected]
        right=sum(r['answer']==catalog[int(r['issue'])]['gold'] for r in selected)
        out[arm]=dict(median_seconds=statistics.median(seconds),correct=right)
    return out


if __name__=='__main__':
    for n,path in enumerate(sys.argv[1:],1):
        print('Session',n,summarize(path))
