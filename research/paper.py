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

rows=list(csv.DictReader(open('exports/decisions.csv')))
names=['Qwen','Qwen constrained','Qwen 1.5B','Qwen + examples','Guarded rules','Risk router']
sets=[[r for r in rows if r['policy']==name] for name in names]
def total(group,key):
    return sum(int(r[key]) for r in group)
def family(group):
    return np.array([total([r for r in group if int(r['family'])==j],'false_close')/25 for j in range(12,24)])
assert [total(g,'false_close') for g in sets]==[213,235,243,107,50,1]
pdf=Canvas('docs/OutcomeBench.pdf',pagesize=(612,792),invariant=1)
pdf.setTitle('When Valid Answers Increase Routing Errors')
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
        text(R,750,'WHEN VALID ANSWERS INCREASE ROUTING ERRORS',8,align='right')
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
page(1)
text(306,719,'When Valid Answers Increase Routing Errors',21,'Times-Bold','center')
text(306,695,'A paired evaluation of automated payment support',15,'Times-Italic','center')
text(306,661,'Franklin Osualaaham',13,'Times-Roman','center')
text(306,645,'Independent research',10,'Times-Italic','center')
y=619
para('<b>Abstract.</b> A support system can send an unparseable answer to a human. What happens when a decoder forces the model to choose a valid answer instead? I evaluated four inference configurations on twelve fictional payment records, using five customer questions and five sampling seeds per record. Restricting the smaller model to a valid action removed all 22 invalid responses but raised incorrect automated closures from 213 to 235 in 300 decisions. A larger model produced more correct decisions and more false closures simultaneously. A subsequent prompt revision reduced errors on the same records, although simple rules still made fewer errors. These results concern routing behavior under a specified fallback policy. Human recovery time and customer outcomes remain unobserved.',10.5,23,14)
title('1    The cost of a fallback')
para('Consider a payment record that says a refund is processing after its deadline. The status is accurate, yet a status update alone would leave the overdue refund uninvestigated. In the policy studied here, an unusable answer sends the case to a reviewer. An accepted but incorrect status closes it. A change in output format can therefore change who handles the case.')
para('Research on AI assistance has measured productivity among support workers [1]. Agent benchmarks also evaluate whether a system reaches a specified task outcome [2]. This study examines a narrower question between those two levels of analysis. When a model selects a routing action, how often does an apparently successful response suppress a required review?')
title('2    Cases and experimental design')
para('I selected five customer utterances in each of three BANKING77 categories [3] covering duplicate charges, pending card payments and missing refunds. The underlying ledger states and the expected actions are fictional. I authored eight records per workflow and reserved four for evaluation. Each record was paired with all five questions in its workflow. The question wording recurs across splits. The model receives the workflow, so this design does not test intent classification.')
para('The evaluation comprises 12 records × 5 questions × 5 trials = 300 decisions per configuration. The unit of variation for uncertainty analysis is the record. Treating all 300 decisions as independent would overstate the diversity of the evidence. Five of the twelve evaluation records require referral under the written policy.')
para('As an example, a customer asking about two debits might have a pending authorization beside a posted payment, two captures of one receipt, or an existing investigation. The expected responses are a pending status, a referral and an investigation update respectively. A single intent label cannot distinguish them.')
end()
page(2)
title('2.1    Inference and outcome coding')
para('The baseline uses Qwen2.5-0.5B-Instruct [4] with Q4_K_M weights, temperature 0.4 and at most three generated tokens. Each of seven letters denotes a status or referral. The parser accepts one exact letter after whitespace removal. The constrained run retains the same prompt, model and seeds but limits decoding to the seven letters. A third run substitutes Qwen2.5-1.5B-Instruct with the original prompt. The short output budget is deliberately held fixed and may disadvantage either model.')
para('After inspecting these results, I gave the larger model four development examples from the matching workflow and restricted its answer set by workflow. This exploratory comparison changes two factors together. All four runs reuse the same evaluation records. The original 300 development calls plus 1,200 evaluation calls account for the 1,500 recorded model executions.')
para('Let A be the parsed action and G the designated action. A false closure occurs when A differs from G and A is neither a referral nor an invalid response. Invalid outputs go to review and count as mismatches. A correct referral contributes to both the match count and the review count.')
title('3    Results')
para('<b>Table 1.</b> Counts per 300 decisions. The final column gives modeled human minutes per decision, assuming six minutes per referral and fifteen per false closure. The last two rows are comparison policies.',10)
cols=[L+3,282,341,398,473,542]
def tableline(values,font='Times-Roman'):
    global y
    y-=14
    for i,v in enumerate(values):
        text(cols[i],y,str(v),10,font,'right' if i else 'left')
line(L,y,R,y,.85)
tableline(['Configuration','Matches','Invalid','Reviews','False closes','Minutes'],'Times-Bold')
y-=5
line(L,y,R,y)
for i,(name,g) in enumerate(zip(['0.5B, baseline','0.5B, constrained','1.5B, original prompt','1.5B, examples + constraints','Guarded rules','Learned referral policy'],sets)):
    if i==4:
        y-=5
        line(L,y,R,y,.3)
    tableline([name]+[total(g,k) for k in ['matched','invalid','review','false_close']]+[f"{total(g,'modeled_minutes')/300:.2f}"])
y-=6
line(L,y,R,y,.85)
y-=12
para('The constrained decoder replaced 22 invalid outputs with 19 released, two processing and one posted action. The number of exact matches remained 37. The larger model matched 19 additional decisions, but referrals dropped from 77 to one. The aggregate match count therefore conceals an increase of 30 false closures relative to baseline.')
para('The revised prompt matched 184 decisions, including 58 of 100 duplicate cases, 72 of 100 pending payments and 54 of 100 refunds. It still closed all 25 variations of the overdue refund record incorrectly. In contrast, the guarded lookup missed two records consistently, accounting for 50 false closures. The rule recognized the word “overdue” but missed “beyond deadline.”')
para('A logistic model estimated error risk from the workflow, predicted label, agreement with lookup, record length and a conflict indicator. After applying the guard, it referred automated decisions with estimated risk over 0.40. This policy left just one false closure by referring 290 of 300 decisions. Only ten decisions remained automated. An error count in isolation gives a misleading impression of operational usefulness.')
end()
page(3)
title('3.1    Sensitivity to case selection')
para('For each pair of configurations, I averaged the difference in false closure indicators over 25 trials per record. I resampled the twelve paired record means with replacement 20,000 times using seed 71. Figure 1 reports percentile intervals. The records were selected by design, so these intervals describe sensitivity to case mix within the benchmark.')
def X(v):
    return 440+v*1.72
y-=5
line(X(0),y,X(0),y-72,.45)
for j,(i,k,label) in enumerate([(1,0,'Constrained vs. baseline'),(2,0,'Larger vs. baseline'),(3,2,'Revised vs. larger')]):
    d=family(sets[i])-family(sets[k])
    lo,hi=np.percentile(np.random.default_rng(71).choice(d,(20000,12)).mean(axis=1)*100,[2.5,97.5])
    m=d.mean()*100
    v=y-12-j*23
    text(L,v-3,label,10)
    text(185,v-3,f'{m:+.1f}  [{lo:+.1f}, {hi:+.1f}]',9.5)
    line(X(lo),v,X(hi),v,1.1)
    for x in [lo,hi]:
        line(X(x),v-3,X(x),v+3)
    pdf.circle(X(m),v,2.7,fill=1)
y-=74
line(X(-80),y,X(50),y)
for v in [-80,-60,-40,-20,0,20,40]:
    text(X(v),y-11,str(v),8.5,align='center')
y-=22
para('<b>Figure 1.</b> Difference in false closure rates in percentage points, with 95% paired bootstrap intervals. Negative values favor the first configuration. The revised prompt was developed after observing the evaluation cases.',9.8)
title('4    Operational interpretation')
para('Let r denote the referral fraction, f the false closure fraction, d review minutes, p the probability that a false closure returns and h total minutes to recover it. Expected labor per decision is rd + fph. For constrained versus baseline decoding the difference is (22/300)(ph − d). At d = 6 and h = 15, the break-even return probability is 0.40. If every error returns, the constrained run requires 198 additional modeled minutes over 300 decisions.')
para('The expression assigns zero labor to unreported errors. A system could appear cheaper because customers abandon unresolved problems. I would retain an independent false closure limit and reject both initial changes. For the revised model, the next test should freeze the prompt and use independently adjudicated cases with unfamiliar terminology.')
title('5    Limitations')
para('The same author specified the records, policies and answer key. No reviewer verified the labels, no bank supplied transaction histories and no participants contributed timing data. The benchmark measures agreement with a routing specification. A field study would need linked repeat contacts, verified task outcomes and timed correction work before estimating savings.')
title('References')
for x in ['[1] Brynjolfsson, E., Li, D. and Raymond, L. R. (2023). Generative AI at Work. NBER Working Paper 31161.','[2] Yao, S. et al. (2024). Tau-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains. arXiv:2406.12045.','[3] Casanueva, I. et al. (2020). Efficient Intent Detection with Dual Sentence Encoders. NLP4ConvAI, 38–45.','[4] Qwen Team (2024). Qwen2.5 Technical Report. arXiv:2412.15115.']:
    para(x,9,0,3)
text(L,y-9,'Code and data: github.com/Thizisfranklin/OUTCOMEBENCH',9,'Times-Italic')
pdf.linkURL('https://github.com/Thizisfranklin/OUTCOMEBENCH',(L,y-12,367,y+3))
y-=10
end()
pdf.save()
