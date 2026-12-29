import React,{useState} from 'react'
import Papa from 'papaparse'
import summary from '../v2/summary.json'
import cases from '../v2/cases.json'
import cards from '../v2/policy.json'
import source from '../v2/evaluation.csv'

const rows=Papa.parse(source,{header:true,skipEmptyLines:true}).data
const models=[...new Set(summary.stats.map(r=>r.model))]
export function Lab(){
 const [model,M]=useState(models[0]),[id,I]=useState(0)
 const c=cases[id], results=rows.filter(r=>r.model===model&&Number(r.id)===id)
 const keys=results.find(r=>r.method==='Retrieval').policy.split(' ')
 const flips=cases.slice(0,60).filter(t=>new Set(rows.filter(r=>r.model===model&&Number(r.id)===t.id&&['Direct','Retrieval'].includes(r.method)).map(r=>r.action)).size>1)
 return <><h1>Does policy retrieval help?</h1>
 <p>Compare saved responses on the same 60 fictional records. Each model knew the payment category. A correct action matches the reference, including a required referral.</p>
 <section><div className="toolbar"><h2>Decisions by method</h2><select aria-label="Model" value={model} onChange={e=>M(e.target.value)}>{models.map(m=><option key={m}>{m}</option>)}</select></div>
 <div className="scroll"><table><thead><tr>{['Method','Correct / 60','Sent to review','Incorrect closures','Labor minutes'].map(k=><th key={k}>{k}</th>)}</tr></thead><tbody>
 {summary.stats.filter(x=>x.model===model).map(x=><tr key={x.method}><td>{x.method}</td><td>{x.matched}</td><td>{x.referred}</td><td>{x.false_close}</td><td>{x.modeled_minutes}</td></tr>)}</tbody></table></div>
 <p>Direct uses a short instruction. Retrieval adds two policy excerpts. Logistic regression and XGBoost send a retrieval answer to review when estimated error risk exceeds 40%. Labor assumes six minutes per referral and fifteen per incorrect closure.</p></section>
 <div className="layout equal"><section><h2>Inspect a decision</h2>
 <div className="actions"><select aria-label="Record" value={id} onChange={e=>I(+e.target.value)}>{cases.slice(0,60).map(t=><option key={t.id} value={t.id}>{t.flow} · {t.id+1}</option>)}</select>
 <button disabled={!flips.length} onClick={()=>I((flips.find(t=>t.id>id)||flips[0]).id)}>Next disagreement ({flips.length})</button></div>
 <p>“{c.question}”</p><p><b>Ledger</b> · {c.record}</p><p><b>Expected</b> · {c.gold}</p>
 {results.map(r=><div className="metric" key={r.method}><span>{r.method}{r.risk?' · '+Math.round(+r.risk*100)+'% risk':''}</span><b>{r.action} {+r.matched?'✓':'×'}</b></div>)}</section>
 <section><h2>Retrieved policy</h2><p>Ranked by word overlap with this ledger. A retrieved excerpt may be irrelevant.</p>
 {keys.map(k=><p key={k}><b>{k}</b> · {cards[c.flow][k]}</p>)}
 <p className="note">A = case update · B = pending · C = posted · D = processing · E = released · F = reversed · G = review</p></section></div>
 <section><h2>How reliable are the risk scores?</h2><p>Brier score measures average squared probability error. Lower is better. The constant baseline always predicts the development error rate. Scores pool {summary.test} automated retrieval answers from four models on the same records.</p>
 {Object.entries(summary.brier).map(([k,v])=><div className="metric" key={k}><span>{k}</span><b>{v.toFixed(4)}</b></div>)}</section></>
}
