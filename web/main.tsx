import {Lab} from './Lab'
import {Upload} from './Upload'
import {FileUp,BarChart3} from 'lucide-react'
import {BookOpen,ChevronRight,ChartNoAxesColumnIncreasing,Download,LayoutDashboard,SlidersHorizontal,ScanSearch,FlaskConical,Timer,GitCompareArrows,Code2} from 'lucide-react'
import matrix from '../results/triage.json'
import React,{useState} from 'react'
import {createRoot} from 'react-dom/client'
import data from '../results/report.json'
import bundle from './model.json'

const {issues,policies,stats,sources}=data
const held=issues.slice(60)
const currency=new Intl.NumberFormat('en-US',{style:'currency',currency:'USD'})
const model=bundle.logs
const variants=bundle.variants
const challengers=['Qwen constrained','Qwen 1.5B','Qwen + examples']
policies.push(...challengers)
held.forEach(c=>c.trials.forEach((t,j)=>variants.forEach(log=>t.actions.push(log[(c.issue-60)*5+j].action))))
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
   if(i>=4)tokens+=i<7?model[c.issue*5+j].tokens:variants[i-7][(c.issue-60)*5+j].tokens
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
function Trace({id,set,initial}){
 const [j,J]=useState(initial)
 const c=issues[id],t=c.trials[j],log=model[id*5+j]
 return <section><div className="toolbar"><select aria-label="Issue" value={id} onChange={e=>set(+e.target.value)}>{held.map(x=><option key={x.issue} value={x.issue}>#{x.issue} · {x.flow} · {x.record}</option>)}</select>
 <select aria-label="Trial" value={j} onChange={e=>J(+e.target.value)}>{[0,1,2,3,4].map(i=><option key={i} value={i}>Trial {i+1}</option>)}</select></div>
 <h2>“{c.question}”</h2><p>TX-{String(id).padStart(4,'0')} · {c.record} · Expected: <b>{c.gold}</b></p>
 <div className="scroll"><table><thead><tr><th>Policy</th><th>Action</th><th>Assessment</th><th>Next step if customer returns</th></tr></thead><tbody>
 {policies.map((p,i)=>{const a=t.actions[i],ok=a===c.gold
 return <tr key={p}><td>{p}</td><td>{a}</td><td>{ok?'Match':review(a)?'Fallback review':'False close'}</td><td>{review(a)?'Review queue':ok?'No correction modeled':'Correct prior status'}</td></tr>})}</tbody></table></div>
 <p>Qwen 0.5B output: {JSON.stringify(log.raw)} · {log.tokens} tokens · {log.ms} ms · Estimated error risk: {t.risk===null?'unscored':(100*t.risk).toFixed(1)+'%'}</p></section>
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
 <h3>Runtime and quality</h3><p>Baseline only · 600 Qwen2.5 0.5B Instruct calls · {stats.tokens.toLocaleString()} tokens · p95 {stats.p95.toFixed(0)} ms. Alert: {stats.invalid}/300 evaluation outputs invalid, above the 5% monitoring threshold. Only {stats.stable}/60 evaluation questions received the same parsed action across five trials.</p>
 <p>Checks minus Qwen at default costs: −$0.84 per decision. Paired 95% bootstrap interval across 12 records: −$1.76 to $0.00. These cases are illustrative and do not support a population savings claim.</p></section>
}
function Release(){
 const sets=[model.slice(300),...variants]
 const names=['Qwen 0.5B',...challengers]
 const metrics=sets.map((log,i)=>{
  let hits=0,invalid=0,refs=0,errors=0
  log.forEach(r=>{
    const a=r.action, gold=issues[r.issue].gold
    hits+=+(a===gold)
    refs+=+review(a)
    errors+=+(!review(a)&&a!==gold)
    invalid+=+(a==='invalid')
  })
  return {name:names[i],hits,refs,errors,invalid}
 })
 const base=metrics[0]
 return <section><small>Release review · same 300 decisions per configuration</small>
 <h2>Should a new configuration replace the baseline?</h2>
 <p>For each change, check whether the model matched more expected actions without increasing false closures, referrals or invalid outputs. A passing result still requires human review.</p>
 <div className="scroll"><table><thead><tr><th>Configuration</th><th>Matched</th><th>Invalid</th><th>Reviews</th><th>False closes</th><th>Decision</th></tr></thead>
 <tbody>{metrics.map(({name,hits,refs,errors,invalid},i)=><tr key={name}><td>{name}</td><td>{hits}</td><td>{invalid}</td><td>{refs}</td><td>{errors}</td><td className={i?'rust':''}>{!i?'Baseline':i===3?'Exploratory':errors>base.errors||invalid>base.invalid||refs>base.refs||hits<=base.hits?'Hold':'Manual review'}</td></tr>)}</tbody></table></div>
 <h3>What changed in the follow-up</h3>
 <p>Qwen + examples gives the larger model four labeled examples and limits answers by workflow. We designed it after inspecting these cases, so it needs a fresh evaluation. The constrained baseline must choose one of seven labels. Invalid answers normally trigger review. Removing that fallback can turn uncertain cases into incorrect automated answers. Compare the same trial under Inspect issues.</p>
 <button onClick={()=>download('OutcomeBench-decisions',[['family','issue','trial','workflow','policy','action','expected','matched','review','false_close','invalid','modeled_minutes'],...held.flatMap(c=>c.trials.flatMap((t,j)=>t.actions.map((a,i)=>[c.family,c.issue,j,c.flow,policies[i],a,c.gold,+(a===c.gold),+review(a),+(!review(a)&&a!==c.gold),+(a==='invalid'),review(a)?6:a===c.gold?0:15])))])}>Download all 3,000 decisions ↓</button>
 <p>CSV uses six minutes per referral and fifteen per correction, with every error returning. These defaults are independent of the simulator sliders.</p></section>
}
function Workspace({inspect}){
 const [p,select]=useState(9)
 const stats=policies.map((name,i)=>{
  let reviews=0,errors=0,matches=0,right=0
  const groups=held.filter(c=>c.issue%5===0).map(c=>{
   let missed=0
   for(const row of issues.slice(c.issue,c.issue+5))for(const t of row.trials){
    const a=t.actions[i]
    if(a===c.gold)matches++
    if(review(a))reviews++
    else if(a!==c.gold){errors++;missed++}
    else right++
   }
   return {...c,missed}
  })
  return {name,errors,reviews,matches,right,groups:groups.sort((a,b)=>b.missed-a.missed)}
 })
 const chosen=stats[p]
 return <><div className="toolbar"><div><h1>Routing performance</h1><p>Original study · 12 ledger records · 5 questions each · 5 trials per question</p></div>
 <select aria-label="Focus policy" value={p} onChange={e=>select(+e.target.value)}>{policies.map((x,i)=><option key={x} value={i}>{x}</option>)}</select></div>
 <div className="kpis">{[['Correct actions',chosen.matches,'of 300 expected actions'],['False closures',chosen.errors,'incorrect automated answers'],['Sent to review',chosen.reviews,'including invalid outputs'],['Modeled labor',usd((chosen.reviews*3+chosen.errors*7.5)/300),'per issue at $30 / hour']].map(([k,n,s],i)=><div key={i}><small>{k}</small><strong>{n}</strong><span>{s}</span></div>)}</div>
 <div className="layout"><section><h2>Where each decision went</h2>
 <div className="legend"><span>Correct automation</span><span>Review</span><span>False closure</span></div>
 <div className="stack labels"><span>Policy</span><div>0%<span>50%</span>100%</div><span>Errors</span></div>
 {stats.map((s,i)=><button className="stack" key={i} aria-pressed={p===i} onClick={()=>select(i)} title={s.right+' correct automated, '+s.reviews+' referred, '+s.errors+' false closures'}>
 <span>{s.name}</span><div>{[s.right,s.reviews,s.errors].map((n,j)=><em key={j} style={{width:n/3+'%'}}/>)}</div><b>{s.errors}</b></button>)}
 <p className="note">Select a policy to update the case list. Correct actions include required referrals.</p></section>
 <section><h2>Cases to investigate</h2><p>{chosen.name} · False closures out of 25</p>
 {chosen.groups.slice(0,5).map(c=><button key={c.issue} className="case" onClick={()=>{
 const actual=issues.slice(c.issue,c.issue+5).find(x=>x.trials.some(t=>!review(t.actions[p])&&t.actions[p]!==x.gold))||c
 const j=actual.trials.findIndex(t=>!review(t.actions[p])&&t.actions[p]!==actual.gold)
 inspect(actual.issue,Math.max(0,j))
 }}><span><small>{c.flow}</small>{c.record}</span><b>{c.missed}</b><ChevronRight size={15}/></button>)}
 <p className="note">Open a case to compare the decisions against the ledger.</p></section></div></>
}

function Sandbox(){
 const [e,E]=useState({workflow:'Refund',status:'processing',ledger:'conflict',overdue:false,investigation:false})
 const [message,M]=useState('')
 const row=matrix.find(r=>Object.keys(e).every(k=>e[k]===r.evidence[k]))!
 const packet=['OutcomeBench | Simulated support handoff','Workflow: '+e.workflow,'Status: '+e.status,'Ledger: '+e.ledger,'Overdue: '+(e.overdue?'yes':'no'),'Investigation open: '+(e.investigation?'yes':'no'),'Action: '+row.action,...row.reasons].join('\n')
 function update(k,v){E({...e,[k]:v});M('')}
 function save(){
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([packet],{type:'text/plain'}));a.download='handoff.txt';a.click()
 setTimeout(()=>URL.revokeObjectURL(a.href),1000);M('Handoff prepared')
 }
 return <><h1>Case simulator</h1><p>Change the evidence to see when a support agent should intervene. The rules run locally. No financial action is taken.</p>
 <div className="layout equal"><section><h2>Transaction evidence</h2>
 {Object.keys(e).slice(0,3).map(k=><label key={k}>{k}<select value={e[k]} onChange={event=>update(k,event.target.value)}>{[...new Set(matrix.map(x=>x.evidence[k]))].map(v=><option key={v}>{v}</option>)}</select></label>)}
 <label className="check"><input type="checkbox" checked={e.overdue} onChange={x=>update('overdue',x.target.checked)}/>Past the resolution deadline</label>
 <label className="check"><input type="checkbox" checked={e.investigation} onChange={x=>update('investigation',x.target.checked)}/>Existing investigation</label></section>
 <section><small>Recommended action</small><h2 className="action">{row.action}</h2>
 <p>{row.reasons.join(' · ')||'The supplied evidence supports a status update under this fictional policy.'}</p>
 <pre>{packet}</pre><button className="primary" onClick={save}>Export handoff <Download size={15}/></button> {message}</section></div></>
}
function App(){
 const [page,T]=useState(location.hash==='#lab'?8:location.hash==='#upload'?7:0),[id,I]=useState(60),[trial,J]=useState(0)
 const names=['Overview','Cost simulator','Inspect issues','Case simulator','Handoff trial','Release review','Evidence','Batch triage','Model lab']
 const icons=[LayoutDashboard,SlidersHorizontal,ScanSearch,FlaskConical,Timer,GitCompareArrows,BookOpen,FileUp]
 function inspect(i,j=0){I(i);J(j);T(2)}
 return <div className="shell"><nav><div className="brand"><ChartNoAxesColumnIncreasing size={28}/>OutcomeBench</div>
 {names.slice(0,7).map((x,i)=>{const Icon=icons[i];return <React.Fragment key={x}>{(i===0||i===3||i===5)&&<small>{i===0?'Analysis':i===3?'Operations':'Research'}</small>}<button aria-pressed={page===i} onClick={()=>T(i)}><Icon size={17}/>{x}</button></React.Fragment>})}
 <button aria-pressed={page===8} onClick={()=>T(8)}><FlaskConical size={17}/>Model lab</button>
 <button className="batch" aria-pressed={page===7} onClick={()=>T(7)}><FileUp size={17}/>Batch triage</button>
 <a className="reports" href="report.html"><BarChart3 size={17}/> Business report ↗</a>
 <a className="repo" href="https://github.com/Thizisfranklin/OUTCOMEBENCH"><Code2 size={16}/> GitHub repository ↗</a></nav>
 <main><header><div>Payment support <ChevronRight size={14}/> <b>{names[page]}</b></div><small>V2 · Demo data</small></header>
 <article>{page===0&&<div className="newStudy"><b>New study · 60 payment cases</b><button onClick={()=>T(8)}>Compare four models →</button><button onClick={()=>T(7)}>Try a CSV →</button></div>}{[<Workspace inspect={inspect}/>,<Compare inspect={inspect}/>,<Trace id={id} set={I} initial={trial}/>,<Sandbox/>,<Study/>,<Release/>,<Evidence/>,<Upload/>,<Lab/>][page]}
 <footer>Fictional ledger records · Modeled labor · Questions from <a href="https://github.com/PolyAI-LDN/task-specific-datasets">PolyAI BANKING77</a> (CC BY 4.0)</footer></article></main></div>
}
createRoot(document.getElementById('root')!).render(<App/>)
