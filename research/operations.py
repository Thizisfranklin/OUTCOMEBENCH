"""One row per evaluated policy decision for Tableau, Power BI and release review."""
import csv
import io
import json
from pathlib import Path

from research.evaluate import miss
from research.experiment import LABELS


def decisions(report, candidate, name="Qwen constrained"):
    rows = list(map(json.loads, Path(candidate).read_text().splitlines()))
    if len(rows) != 300:
        raise ValueError('Expected exactly 300 challenger decisions')
    for index, result in enumerate(rows):
        issue = 60 + index // 5
        trial = index % 5
        c = report['issues'][issue]
        if (result['issue'], result['trial'], result['seed']) != (issue, trial, 401+issue*5+trial):
            raise ValueError('Challenger ordering or sampling seed mismatch')
        if LABELS.get(result['raw'], 'invalid') != result['action']:
            raise ValueError('Inconsistent output label')
        actions = c['trials'][trial]['actions'] + [result['action']]
        for name, action in zip(report['policies']+[name], actions, strict=True):
            review = int(action in ('review', 'invalid'))
            error = int(miss(action, c['gold']))
            yield dict(family=c['family'], issue=issue, trial=trial, workflow=c['flow'],
                       policy=name, action=action, expected=c['gold'],
                       matched=int(action==c['gold']), review=review, false_close=error,
                       invalid=int(action=='invalid'), modeled_minutes=6*review+15*error)


def export(rows):
    out = io.StringIO(newline='')
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def compare(rows, policy="Qwen constrained"):
    def metrics(name):
        selected = [r for r in rows if r['policy']==name]
        if len(selected) != 300:
            raise ValueError('Incomparable policy samples')
        return {k:sum(r[k] for r in selected)
                for k in ('matched','review','false_close','invalid','modeled_minutes')}
    old, new = metrics('Qwen'), metrics(policy)
    reasons = []
    for key in ('false_close','review','invalid'):
        if new[key] > old[key]:
            reasons.append(key+' increased')
    if new['matched'] <= old['matched']:
        reasons.append('no increase in matched decisions')
    return dict(baseline=old, candidate=new, blockers=reasons,
                recommendation='hold' if reasons else 'manual review')


def batch(report, constrained='results/constrained.jsonl', larger='results/larger.jsonl'):
    rows = list(decisions(report, constrained))
    rows.extend(r for r in decisions(report, larger, 'Qwen 1.5B') if r['policy']=='Qwen 1.5B')
    rows.extend(r for r in decisions(report, 'results/revised.jsonl', 'Qwen + examples') if r['policy']=='Qwen + examples')
    if len(rows)!=3000 or len({(r['issue'],r['trial'],r['policy']) for r in rows})!=3000:
        raise ValueError('Duplicate or incomplete policy evaluation')
    return rows


def verdicts(rows):
    checks={name:compare(rows,name) for name in ['Qwen constrained','Qwen 1.5B','Qwen + examples']}
    followup=checks['Qwen + examples']
    followup['blockers'].append('case set reused during design')
    followup['recommendation']='exploratory'
    return checks


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--require-review', choices=['Qwen constrained','Qwen 1.5B'])
    parser.add_argument('--constrained',default='results/constrained.jsonl')
    parser.add_argument('--larger',default='results/larger.jsonl')
    args=parser.parse_args()
    rows=batch(json.loads(Path('results/report.json').read_text()),args.constrained,args.larger)
    Path('decisions.csv').write_text(export(rows))
    decisions_by_policy=verdicts(rows)
    summary=json.dumps(decisions_by_policy,indent=2)
    Path('comparison.json').write_text(summary+chr(10))
    print(summary)
    if args.require_review and decisions_by_policy[args.require_review]['blockers']:
        raise SystemExit(2)
