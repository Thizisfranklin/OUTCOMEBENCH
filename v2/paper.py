"""Rebuild the archived manuscript with ReportLab and NumPy from the repo root."""
import csv
from pathlib import Path
import numpy as np
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

fontroot=Path('/usr/share/fonts/truetype/liberation')
if fontroot.is_dir():
    for style in ('Regular','Bold','Italic','BoldItalic'):
        pdfmetrics.registerFont(TTFont('Paper'+style,str(fontroot / ('LiberationSerif-'+style+'.ttf'))))
    pdfmetrics.registerFontFamily('PaperRegular',normal='PaperRegular',bold='PaperBold',italic='PaperItalic',boldItalic='PaperBoldItalic')
    fonts={'Times-Roman':'PaperRegular','Times-Bold':'PaperBold','Times-Italic':'PaperItalic'}
else:
    fonts={}

pdf=Canvas('docs/OutcomeBench-V2.pdf',pagesize=(612,792),invariant=1)
pdf.setTitle('Policy Retrieval in Payment Support')
pdf.setAuthor('Franklin Osualaaham')
L,R=66,546
def line(x,y,x2,y2,w=.5):
    pdf.setLineWidth(w)
    pdf.line(x,y,x2,y2)
def text(x,y,s,size=10,font='Times-Roman',align='left'):
    pdf.setFont(fonts.get(font,font),size)
    {'left':pdf.drawString,'right':pdf.drawRightString,'center':pdf.drawCentredString}[align](x,y,s)
def page(n):
    global y
    if n>1:
        pdf.showPage()
        text(L,750,'FRANKLIN OSUALAAHAM',8)
        text(R,750,'POLICY RETRIEVAL IN PAYMENT SUPPORT',8,align='right')
        line(L,743,R,743)
    y=724
    line(L,48,R,48)
    text(L,33,'OutcomeBench     /     Independent research manuscript     /     December 2026',9,'Times-Italic')
    text(R,33,str(n),10,align='right')
def para(s,size=11.5,indent=0,gap=8):
    global y
    p=Paragraph(s,ParagraphStyle('p',fontName=fonts.get('Times-Roman','Times-Roman'),fontSize=size,leading=size*1.28,alignment=4))
    h=p.wrap(R-L-indent*2,800)[1]
    y-=h
    p.drawOn(pdf,L+indent,y)
    y-=gap
def title(s):
    global y
    y-=12
    text(L,y,s,14,'Times-Bold')
    y-=9
def end():
    print('remaining points',round(y-49))
    assert y>48
import json
with open('v2/evaluation.csv') as file:
    rows=list(csv.DictReader(file))
data=json.loads(Path('v2/summary.json').read_text())
models=list(dict.fromkeys(r['model'] for r in rows))
def group(m,k):
    return next(x for x in data['stats'] if x['model']==m and x['method']==k)
def vector(m,k):
    sub=sorted([r for r in rows if r['model']==m and r['method']==k],key=lambda r:int(r['id']))
    return np.array([int(r['false_close']) for r in sub])
def table(head,entries,x):
    global y
    line(L,y,R,y)
    for i,row in enumerate([head]+entries):
        y-=16
        for j,v in enumerate(row):
            text(x[j],y,str(v),10.5,'Times-Bold' if not i else 'Times-Roman','right' if j else 'left')
        if not i:line(L,y-5,R,y-5,.3)
    line(L,y-6,R,y-6)
    y-=14

delta=np.stack([vector(m,'Retrieval')-vector(m,'Direct') for m in models])
avg=delta.mean(axis=0)
rng=np.random.default_rng(701)
boots=np.hstack([rng.choice(a,(10000,20)) for a in np.split(avg,3)])
lo,hi=np.percentile(100*boots.mean(axis=1),[2.5,97.5])
page(1)
text(306,716,'Policy Retrieval in Payment Support',22,'Times-Bold','center')
text(306,692,'A paired study of incorrect closures and referral burden',14,'Times-Italic','center')
text(306,664,'Franklin Osualaaham',12,'Times-Roman','center')
y=635
para(f'<b>Abstract.</b> When a support system can defer a case, fewer automated errors may simply mean more work for agents. I compared four local language models on 60 constructed payment records. Adding two retrieved policy excerpts changed the mean incorrect closure rate by {100*avg.mean():+.1f} percentage points (paired bootstrap interval {lo:+.1f} to {hi:+.1f}). Across the 240 paired responses, retrieval removed {(delta<0).sum()} incorrect closures and introduced {(delta>0).sum()}. Under a full-return scenario, the lowest estimated workload was 366 minutes versus 360 for universal review. These are modeled costs under a fictional policy.',11,18)
title('1    Design')
para('A refund may still be processing after its promised date. Reporting that status is factually plausible, yet the reference policy requires escalation. I treat a non-referral that differs from the required action as an incorrect closure. An unnecessary referral counts against exact agreement and consumes review time, but it does not count as an incorrect closure.')
para('I wrote 20 ledger records each for duplicate charges, pending authorizations and refunds, then paired them by category with unused BANKING77 questions [1]. The ledger determines the reference action even when the message suggests otherwise. Each model received the category, message, record and a common instruction. Greedy decoding allowed one of seven action codes. The retrieval condition added two excerpts ranked by shared words of four or more letters within the category [2].')
title('2    Paired outcomes')
def pair(m,key):
    return ' / '.join(str(group(m,k)[key]) for k in ('Direct','Retrieval'))
table(['Model','Exact','Referrals','Errors','Minutes'],[[m,*[pair(m,k) for k in ['matched','referred','false_close','modeled_minutes']]] for m in models],[L,248,347,442,R])
para('<i>Table 1.</i> Direct / retrieval counts per 60 cases. Minutes assume six per referral and fifteen per incorrect closure if every error returns for correction. Referring every case costs 360 minutes and produces zero incorrect closures by definition.',10.5)
para('The unit of resampling is a ledger record. I averaged the four paired error differences within each record, then drew 10,000 samples with replacement within workflow. The 2.5th and 97.5th percentiles describe sensitivity to this case mix. They cannot address selection bias or establish a population effect.',11)
total=lambda k,col:sum(group(m,k)[col] for m in models)
para(f'Across models, referrals changed from {total("Direct","referred")} to {total("Retrieval","referred")} out of 240 responses. Exact matches changed from {total("Direct","matched")} to {total("Retrieval","matched")}. These totals weight models equally. They do not represent 240 independent customers. The two prompts differ in length and content, so this comparison cannot separate additional instructions from lexical matching.',11)
end()
page(2)
title('3    Selective referral')
para(f'I fitted two error predictors on {data["train"]} automated retrieval answers from 24 earlier development records. Both use the proposed action, workflow, text length, exception cues and agreement with the direct response. This last feature requires two model calls. For each automated proposal with a predicted error probability above 0.40, I substituted human review. That cutoff follows from the scenario costs, since 6 / 15 = 0.40. It assumes calibrated probabilities and successful review.')
matrix=[]
for m in models:
    for k in ['Logistic','XGBoost']:
        g=group(m,k)
        matrix.append([m if k=='Logistic' else '',k,g['matched'],g['referred'],g['false_close'],g['modeled_minutes']])
table(['Model','Filter','Exact','Reviews','Errors','Minutes'],matrix,[L,252,324,406,476,R])
para('<i>Table 2.</i> Filtered retrieval decisions on the same 60 records. The two filters share candidate answers. Neither can replace one automated action with a different automated action.',10.5)
scores=data['brier']
para(f'On {data["test"]} automated test proposals, the mean squared probability error (Brier score [3]) was {scores["Logistic"]:.3f} for logistic regression, {scores["XGBoost"]:.3f} for boosted trees and {scores["Constant"]:.3f} for a constant prediction equal to the development error rate. Lower values are preferable. The small number of distinct development cases limits the reliability of these estimates.')
title('4    Two failures of status-based reasoning')
para('In record 50, a refund remained outstanding after its promised date. Qwen 3B initially labeled it posted. With the overdue-refund rule among the two excerpts, the model correctly referred the case. This prevented an incorrect closure while adding a visible task to the review queue.')
para('In record 27, the processor returned no data. The direct answer correctly requested review. Retrieval supplied two rules about active and expired authorizations. The model then reported a posted payment. No evidence supported that status. Because the retriever always returns two excerpts, even a query with no matching words produces context. A minimum relevance threshold and a mandatory evidence check merit separate evaluation.')
para('These examples were selected after scoring to illustrate opposite changes. The paired design measures the effect of supplying the two excerpts together. It cannot attribute the reversal to one sentence or establish that the model followed a particular reasoning process.',11)
end()
page(3)
title('5    Operational interpretation')
para('Let H denote referrals, E incorrect automated closures and r the fraction of those errors that return. The workload model assumes successful review, fixed handling times, and no staff time for a correct automated answer. For the same 60 records, expected labor in minutes is')
text(306,y-14,'L(r) = 6H + 15rE,      0 <= r <= 1.',13,'Times-Italic','center')
y-=36
table(['Policy','H','E','r = 0.50','r = 0.75','r = 1.00'],[['Universal review',60,0,360,360,360],['Qwen 3B, retrieval',16,18,231,298.5,366],['Qwen 3B, boosted filter',39,9,301.5,335.25,369]],[L,255,302,385,463,R])
para('<i>Table 3.</i> Estimated minutes by return fraction. Routing decisions remain fixed throughout. The review baseline assumes that a human resolves every case in six minutes.',10.5)
para('For Qwen 3B with retrieval, the workload equals universal review at r = (360 - 96) / 270, or about 97.8%. Below that point fewer returns reduce recorded labor, even if customers leave with the same 18 unresolved errors. At full return, adding the boosted filter trades 23 additional referrals for nine fewer incorrect closures, an increase of just three minutes. The operational preference depends on how much harm an error causes.')
title('6    Release decision and external validity')

best=min(data['stats'],key=lambda r:r['modeled_minutes'])
para(f'The lowest modeled workload among the tested configurations was {best["modeled_minutes"]} minutes ({best["model"]}, {best["method"]}), with {best["false_close"]} incorrect closures. Selecting the minimum after inspecting these results risks overstating performance. At an illustrative ceiling of 5% (three errors), none of the 16 configurations qualifies. I would retain human review.')
para('A separate three-class intent classifier identified 119 of 120 BANKING77 questions correctly. That task excludes other intents and never asks whether a transaction is safe to close. The experiment supplies the workflow directly. A deployment study would require independent adjudication, out-of-scope requests, linked repeat contacts and measured agent time. The author wrote both policies and labels. No customer outcome was observed.')
para('Before a live trial, I would freeze the prompts and score new cases in parallel with human handling. A reviewer blinded to the proposed action would label each case. A follow-up window would capture reopened tickets, including those assigned a new identifier.',11)
para('<b>Reproducibility.</b> The archived predictions, prompts, model revisions and scoring scripts are available at <link href="https://github.com/Thizisfranklin/OUTCOMEBENCH">github.com/Thizisfranklin/OUTCOMEBENCH</link>. The public application at <link href="https://outcomebench.onrender.com/">outcomebench.onrender.com</link> replays saved model decisions. Its interactive triage endpoint applies a separate rule set.',10)
title('References')
para('[1] Casanueva et al. (2020). Efficient Intent Detection with Dual Sentence Encoders. NLP4ConvAI.<br/>[2] Lewis et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. NeurIPS. The present study uses lexical retrieval without joint training.<br/>[3] Brier (1950). Verification of forecasts expressed in terms of probability. Monthly Weather Review 78, 1-3.',9.8)
end()
pdf.save()
