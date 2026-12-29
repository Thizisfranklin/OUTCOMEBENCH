import React,{useState} from 'react'
import {createRoot} from 'react-dom/client'
import data from '../results/report.json'
import model from './model.json'

const {issues,policies,stats,sources}=data
const held=issues.slice(60)
const currency=new Intl.NumberFormat('en-US',{style:'currency',currency:'USD'})
const usd=(n:number)=>currency.format(n)
const review=(a:string)=>['review','invalid'].includes(a)
function download(name:string, rows:any[][]){
 const csv=rows.map(r=>r.map(x=>JSON.stringify(String(x))).join(',')).join('\n')
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}))
 a.download=name+'.csv'
 a.click()
 setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
function Slider({name,value,set,max,unit}){
 return <label>{name}<output>{value} {unit}</output>
 <input type="range" min="0" max={max} value={value} onChange={e=>set(+e.target.value)}/></label>
}
function Compare({inspect}){
 const [flow,F]=useState('All workflows'),[rate,W]=useState(30),[direct,D]=useState(6),
 [recovery,R]=useState(15),[returns,P]=useState(100),[price,C]=useState(0)
 const cases=held.filter(c=>flow==='All workflows'||c.flow===flow)
 const n=cases.length*5
 const rows=policies.map((p,i)=>{
  let hits=0,refs=0,errors=0,tokens=0
  cases.forEach(c=>c.trials.forEach((t,j)=>{
   const a=t.actions[i]
   hits+=+(a===c.gold)
   refs+=+review(a)
   errors+=+(!review(a)&&a!==c.gold)
   if(i>=4)tokens+=model[c.issue*5+j].tokens
  }))
  return [p,hits,refs,errors,(rate/60*(refs*direct+errors*recovery*returns/100)+price*tokens/1000)/n] as const
 })
 const peak=Math.max(...rows.map(x=>x[4]),.001)
 return <><div className="toolbar"><select aria-label="Workflow" value={flow} onChange={e=>F(e.target.value)}>
 {['All workflows','Duplicate','Pending','Refund'].map(x=><option key={x}>{x}</option>)}</select>
 <button onClick={()=>download('comparison',[['policy','matches','reviews','false closes','USD per decision','workflow','hourly USD','review minutes','repair minutes','return percent','USD per 1k tokens'],...rows.map(r=>[...r,flow,rate,direct,recovery,returns,price])])}>Export comparison ↓</button></div>
 <div className="layout"><section><small>Evaluation set · {cases.length/5} records × 5 questions × 5 trials</small><h2>Where automation creates more work</h2>
 <div className="scroll"><table><thead><tr><th>Policy</th><th>Matched</th><th>Reviews</th><th>False closes</th><th>Cost / issue</th></tr></thead><tbody>
 {rows.map(([p,h,r,e,c],i)=><tr key={p}><td>{p}</td><td>{h}/{n}</td><td>{r}</td><td className={e>0?'rust':''}>{e}</td><td>{usd(c)}<div className="track"><div style={{width:c/peak*100+'%'}}/></div></td></tr>)}</tbody></table></div>
 <p>Adding checks to Qwen changes modeled cost by <b>{usd(rows[5][4]-rows[4][4])}</b> per issue. The router uses a fixed 40% threshold throughout this sensitivity analysis.</p>
 <button onClick={()=>inspect(cases[0].issue)}>Trace the first issue →</button></section>
 <aside><small>Scenario inputs</small><h2>Cost simulator</h2>
 <Slider name="Labor" value={rate} set={W} max={100} unit="$/hr"/>
 <Slider name="Direct review" value={direct} set={D} max={30} unit="min"/>
 <Slider name="Correction" value={recovery} set={R} max={60} unit="min"/>
 <Slider name="Return probability" value={returns} set={P} max={100} unit="%"/>
 <Slider name="Inference" value={price} set={C} max={5} unit="$/1k tokens"/>
 <p>Correction includes review. Unreported errors carry no labor cost. Local inference defaults to zero billed tokens.</p></aside></div>
 <details><summary>What counts as a false closure?</summary><p>A wrong automated status counts as a false closure. A review can be unnecessary without being a false closure. Invalid responses go to review and never count as matches. A match verifies routing only. Rule decisions repeat for comparability.</p></details></>
}
function Trace({id,set}){
 const [j,J]=useState(0)
 const c=issues[id],t=c.trials[j],log=model[id*5+j]
 return <section><div className="toolbar"><select aria-label="Issue" value={id} onChange={e=>set(+e.target.value)}>{held.map(x=><option key={x.issue} value={x.issue}>#{x.issue} · {x.flow} · {x.record}</option>)}</select>
 <select aria-label="Trial" value={j} onChange={e=>J(+e.target.value)}>{[0,1,2,3,4].map(i=><option key={i} value={i}>Trial {i+1}</option>)}</select></div>
 <h2>“{c.question}”</h2><p>TX-{String(id).padStart(4,'0')} · {c.record} · Expected: <b>{c.gold}</b></p>
 <div className="scroll"><table><thead><tr><th>Policy</th><th>Action</th><th>Assessment</th><th>Next step if customer returns</th></tr></thead><tbody>
 {policies.map((p,i)=>{const a=t.actions[i],ok=a===c.gold
 return <tr key={p}><td>{p}</td><td>{a}</td><td>{ok?'Match':review(a)?'Fallback review':'False close'}</td><td>{review(a)?'Review queue':ok?'No correction modeled':'Correct prior status'}</td></tr>})}</tbody></table></div>
 <p>Qwen output: {JSON.stringify(log.raw)} · {log.tokens} tokens · {log.ms} ms · Estimated error risk: {t.risk===null?'unscored':(100*t.risk).toFixed(1)+'%'}</p></section>
}
function Study(){
 const [order]=useState(()=>Array.from({length:12},(_,i)=>({id:60+i*5+Math.floor(Math.random()*5),key:Math.random()})).sort((a,b)=>a.key-b.key))
 const [start,S]=useState(0),[visible,V]=useState(false),[rows,A]=useState<any[][]>([]),[offset]=useState(()=>Math.round(Math.random()))
 const c=issues[order[rows.length]?.id],rich=!!((rows.length+offset)%2)
 function answer(label:string){
 A([...rows,[c.issue,rich?'evidence':'minimal',Math.round(performance.now()-start),label,c.gold,label===c.gold,visible]])
 S(0);V(false)
 }
 return <section><small>Local exercise · {rows.length}/12 completed</small><h2>Human handoff trial</h2>
 <p>Choose the correct action as quickly and accurately as you can. Review conflicts, missed deadlines, unavailable evidence and two captured payments with no case. Report an existing investigation as a case update. Otherwise report the ledger status.</p>
 {!start&&c&&<button onClick={()=>S(performance.now())}>Start timed case →</button>}
 {!!start&&c&&<><h3>{c.question}</h3><p>Handoff · {c.flow} inquiry · TX-{String(c.issue).padStart(4,'0')}</p>
 {rich||visible?<p>Ledger: <b>{c.record}</b></p>:<button onClick={()=>V(true)}>Retrieve ledger</button>}
 <div className="actions">{['pending','posted','processing','released','reversed','case update','review'].map(x=><button key={x} onClick={()=>answer(x)}>{x}</button>)}</div></>}
 {!c&&<><p>{rows.filter(x=>x[5]).length} correct. Your own practice session cannot establish team productivity.</p>
 <table><thead><tr><th>Handoff</th><th>Correct</th><th>Median time</th></tr></thead><tbody>{['minimal','evidence'].map(arm=>{
 const group=rows.filter(x=>x[1]===arm), times=group.map(x=>x[2]).sort((a,b)=>a-b)
 return <tr key={arm}><td>{arm}</td><td>{group.filter(x=>x[5]).length}/6</td><td>{((times[2]+times[3])/2000).toFixed(1)} s</td></tr>
})}</tbody></table>
 <button onClick={()=>download('handoffs',[['issue','arm','ms','answer','gold','correct','opened ledger'],...rows])}>Download session ↓</button></>}
 <p>Random case order and alternating handoffs with a random starting condition. Time includes ledger retrieval. Responses stay in memory and reset if you leave this tab.</p></section>
}
function Evidence(){
 return <section><small>Sources and monitoring · Frozen run</small><h2>What the evidence supports</h2>
 <h3>Customer language</h3><p>15 of 120 BANKING77 questions paired with 24 fictional records. The same wording appears in both splits. Only the records change.</p>
 <h3>Complaint signals</h3><p>The first 100,000 rows of a CFPB bulk snapshot contained {sources.official_cards} credit card product matches. A separate archived sample supplied {sources.narratives} distinct credit card narratives. Overlapping phrase matches: {Object.entries(sources.mentions).map(([k,v])=>k+' '+v).join(' · ')}. These mentions cannot identify AI failures.</p>
 <h3>Transfer paths</h3><p>{sources.transfer_paths.length} of {sources.tasks} τ²-bench banking tasks specify agent transfer. Reference paths include 1–37 total actions. We audited annotations only.</p>
 <h3>Runtime and quality</h3><p>600 Qwen2.5 0.5B Instruct calls · {stats.tokens.toLocaleString()} tokens · p95 {stats.p95.toFixed(0)} ms. Alert: {stats.invalid}/300 evaluation outputs invalid, above the 5% monitoring threshold. Only {stats.stable}/60 evaluation questions received the same parsed action across five trials.</p>
 <p>Checks minus Qwen at default costs: −$0.84 per decision. Paired 95% bootstrap interval across 12 records: −$1.76 to $0.00. These cases are illustrative and do not support a population savings claim.</p></section>
}
function App(){
 const [page,T]=useState(0),[id,I]=useState(60)
 return <main><header><strong><i/> OutcomeBench</strong><small>Financial support / Study 01</small></header>
 <h1>What does a missed issue cost?</h1><p>Compare seven routing policies on fictional payment records. Decisions are observed. Labor costs are modeled.</p>
 <nav>{['Compare policies','Inspect issues','Handoff trial','Evidence'].map((x,i)=><button key={x} aria-pressed={page===i} onClick={()=>T(i)}>{x}</button>)}</nav>
 {[<Compare inspect={id=>{I(id);T(1)}}/>,<Trace id={id} set={I}/>,<Study/>,<Evidence/>][page]}
 <footer>OutcomeBench · <a href="https://github.com/Thizisfranklin/OUTCOMEBENCH">Source and research brief ↗</a> · Questions from <a href="https://github.com/PolyAI-LDN/task-specific-datasets">PolyAI BANKING77</a> · CC BY 4.0</footer></main>
}
createRoot(document.getElementById('root')!).render(<App/>)
