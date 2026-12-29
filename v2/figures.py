"""Regenerate the README figures and MLflow run table from the frozen study."""
from pathlib import Path
import json
from html import escape

data=json.loads(Path('v2/summary.json').read_text())
runs=json.loads(Path('v2/mlflow-runs.json').read_text())
assert [{k:v for k,v in r.items() if k!='run_id'} for r in runs]==data['stats']
out=Path('docs')
def start(height,bg):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 {height}" width="1100" height="{height}" font-family="Arial, sans-serif"><rect width="100%" height="100%" rx="18" fill="{bg}"/>']
def label(x,y,s,size=20,color='#17283e',weight=400):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(str(s))}</text>')
def box(x,y,w,h,color):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{color}"/>')
def save(name):
    (out/name).write_text('\n'.join(svg+['</svg>']))
svg=start(322,'#10243a')
label(42,46,'OUTCOMEBENCH     /     PAYMENT SUPPORT                                      RELEASE REVIEW     02',18,'#9be8d3',700)
label(42,110,'Who finishes the work when the bot closes a case?',39,'white',700)
label(42,150,'Estimated staff time for 60 fictional cases  ·  Every incorrect closure returns for correction',22,'#c3d3e3')
for y,name,n,col in [(196,'All human review',360,'#94ecd4'),(252,'Lowest model workload',min(r['modeled_minutes'] for r in runs),'#ffbf7a')]:
    label(42,y+21,name,21,'white',600)
    box(315,y,n*1.55,26,col)
    label(915,y+22,f'{n} min',25,col,700)
save('workload.svg')
svg=start(420,'#f2f6fa')
label(38,48,'Incorrect closures fell for all four models',32,weight=700)
label(38,84,'Cases closed with the wrong action, out of 60 per model. Lower is better.',21)
for i,(name,color) in enumerate([('Direct prompt','#64748b'),('With policy retrieval','#08786c')]):
    box(39+225*i,109,19,19,color)
    label(68+225*i,125,name,19)
for i in range(4):
    a,b=runs[4*i:4*i+2]
    y=156+64*i
    label(38,y+28,a['model'],22,weight=600)
    for j,(r,col) in enumerate([(a,'#64748b'),(b,'#08786c')]):
        n=r['false_close']
        box(240,y+23*j,n*15,17,col)
        label(251+n*15,y+16+23*j,n,19,col,700)
save('closures.svg')
lines=['# OutcomeBench · MLflow run history','','[Open the model comparison](https://thizisfranklin.github.io/OUTCOMEBENCH/#lab) · [Raw run IDs](../v2/mlflow-runs.json) · [Launch MLflow locally](v2.md#data-and-replay)','',f"Saved experiment **OutcomeBench V2** · Evaluation fingerprint `{data['fingerprint']}`. Each run scores the same 60 test records. The two learned filters reuse the retrieval responses. Minutes assume every incorrect closure returns.",'','| Model | Method | Correct | Reviews | Incorrect closures | Minutes | Run ID |','|---|---|---:|---:|---:|---:|---|']
for r in runs:
    lines.append('| {model} | {method} | {matched} | {referred} | {false_close} | {modeled_minutes} | `{run_id}` |'.format(**r))
(out/'runs.md').write_text('\n'.join(lines)+'\n')
