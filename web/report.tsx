import React,{useState} from 'react'
import {createRoot} from 'react-dom/client'
import {ArrowLeft,Printer,Download,ArrowUpRight} from 'lucide-react'
import Papa from 'papaparse'
import payload from './report-data.json'

const usd=new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',maximumFractionDigits:0})
const pct=(x:number)=>(100*x).toFixed(1)+'%'
function Report(){
 const [dataset,S]=useState(payload.studies.length-1),[workflow,W]=useState('All workflows'),[volume,V]=useState(10000),[rate,R]=useState(30),[returns,P]=useState(100),[limit,L]=useState(5)
 const study=payload.studies[dataset]
 const scores=study.rows.filter(r=>r.workflow===workflow).map(r=>{
  const hours=(r.review*6+r.errors*15*returns/100)/r.n*volume/60
  return {...r,hours,cost:rate*hours,fail:r.errors/r.n,work:r.review/r.n}
 }).sort((a,b)=>a.cost-b.cost)
 const [focus,F]=useState('')
 const choice=scores.find(r=>r.policy===focus)||scores[0]
 const qualified=scores.filter(x=>x.fail*100<=limit)
 const max=Math.max(1,...scores.map(x=>x.hours))
 function csv(){
  const data=scores.map(r=>({...r,incoming_issues:volume,hourly_usd:rate,return_pct:returns,limit_pct:limit,study:study.title}))
  const a=document.createElement('a')
  a.href=URL.createObjectURL(new Blob([Papa.unparse(data)],{type:'text/csv'}));a.download='support-planning.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
 }
 return <div className="report">
 <header><a href="./index.html"><ArrowLeft size={16}/> OutcomeBench</a><small>OPERATIONS REPORT &nbsp; / &nbsp; {payload.date} UTC</small>
 <div><button onClick={csv}><Download size={14}/> CSV</button><button onClick={()=>window.print()}><Printer size={14}/> Print</button></div></header>
 <article><h1>Support capacity &amp; quality</h1>
 <p>Estimate staffing needs for a given case volume. Select a policy to see how much work comes from direct reviews and corrections.</p>
 <div className="filters"><label>Experiment<select value={dataset} onChange={e=>{S(+e.target.value);F('')}}>{payload.studies.map((x,i)=><option value={i} key={i}>{x.title}</option>)}</select></label>
 <label>Workflow<select value={workflow} onChange={e=>W(e.target.value)}>{['All workflows','Duplicate','Refund','Pending'].map(x=><option key={x}>{x}</option>)}</select></label>
 <label>Issues per month<input type="number" min="1" max="10000000" value={volume} onChange={e=>V(Math.min(1e7,Math.max(1,+e.target.value)))}/></label>
 <label>Hourly cost ($)<input type="number" min="0" max="500" value={rate} onChange={e=>R(Math.min(500,Math.max(0,+e.target.value)))}/></label>
 <label>Errors returning (%)<input type="number" min="0" max="100" value={returns} onChange={e=>P(Math.min(100,Math.max(0,+e.target.value)))}/></label>
 <label>Error ceiling (%)<input type="number" min="0" max="100" value={limit} onChange={e=>L(Math.min(100,Math.max(0,+e.target.value)))}/></label></div>
 <div className="callout"><b>{qualified.length} of {scores.length} policies meet the selected error ceiling.</b> {qualified.length?'Lowest modeled labor among qualifying policies: '+qualified[0].policy+'.':'No policy qualifies. Review failure cases before changing the threshold.'} This screen alone cannot establish safety.</div>
 <div className="layout"><section><h2>Monthly hours by policy</h2><div className="legend"><span>Direct review</span><span>Correction</span></div>
 {scores.map(x=><button className="stack" aria-pressed={x.policy===choice.policy} key={x.policy} onClick={()=>F(x.policy)}><span>{x.policy}</span><div><em style={{width:x.work*volume*10/max+'%'}}/><em style={{width:x.fail*volume*returns*.25/max+'%'}}/></div><b>{Math.round(x.hours).toLocaleString()}</b></button>)}</section>
 <section><small>SELECTED POLICY</small><h2>{choice.policy}</h2>
 <div className="big">{usd.format(choice.cost)}</div><p>Estimated monthly labor</p>
 {Object.entries({'Automatic closures in error':pct(choice.fail),'Human review rate':pct(choice.work),'Review hours':(choice.work*volume/10).toFixed(1),'Correction hours':(choice.fail*volume*.25*returns/100).toFixed(1),'Evaluation decisions':choice.n}).map(([k,v])=><div className="metric" key={k}><span>{k}</span><b>{v}</b></div>)}
 <p className="note">Each direct review takes six minutes. A returning error takes fifteen minutes including review. Costs omit infrastructure, customer harm and waiting time.</p></section></div>
 <section><h2>Evidence behind the estimates</h2><p>{study.note} The report refreshes when the dataset is rebuilt. It contains no live customer traffic.</p>
 <div className="scroll"><table><thead><tr>{['Policy','Correct','Reviews','False closures','Error rate','Labor / month','Within ceiling'].map(x=><th key={x}>{x}</th>)}</tr></thead><tbody>
 {scores.map(x=><tr key={x.policy}><td>{x.policy}</td><td>{x.matches}/{x.n}</td><td>{x.review}</td><td>{x.errors}</td><td>{pct(x.fail)}</td><td>{usd.format(x.cost)}</td><td>{x.fail*100<=limit?'Yes':'No'}</td></tr>)}</tbody></table></div></section>
 <footer>Scenario analysis · Rates shown per incoming decision · <a href="https://github.com/Thizisfranklin/OUTCOMEBENCH">Methods <ArrowUpRight size={11}/></a></footer>
 </article></div>
}
createRoot(document.getElementById('root')!).render(<Report/>)
