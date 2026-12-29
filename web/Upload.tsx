import React,{useState} from 'react'
import {FileUp,Download} from 'lucide-react'
import Papa from 'papaparse'
import {fields,sample,parseCases} from './batch.mjs'
function save(name,rows){
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([Papa.unparse(rows,{escapeFormulae:true})],{type:'text/csv'}))
 a.download=name+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
export function Upload(){
 const [rows,set]=useState([]),[error,fail]=useState(''),[message,M]=useState(''),[only,O]=useState(false),[note,N]=useState(''),[busy,B]=useState(false)
 const [history,H]=useState('')
 React.useEffect(()=>{if(location.hostname.endsWith('.chatgpt.site'))fetch('/v2/batches').then(r=>r.json()).then(i=>H(i.count+' saved batches · '+i.cases+' cases · '+i.reviews+' reviews')).catch(()=>H('History unavailable'))},[])
 function run(csv){
  set([]);fail('');N('');O(false)
  try{set(parseCases(csv))}catch(e){fail(e.message)}
 }
 async function file(f){
  if(!f)return
  if(!/\.csv$/i.test(f.name)||f.size>250000){set([]);fail('Choose a .csv file up to 250 KB.');return}
  try{run(await f.text())}catch{fail('Cannot read this file.');set([])}
 }
 const reviews=rows.filter(x=>x.action==='review'),selected=only?reviews:rows
 async function persist(){
  B(true)
  try{
   const response=await fetch('/v2/batches',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({total:rows.length,reviews:reviews.length})})
   if(!response.ok)throw Error()
   const info=await response.json()
   H(info.count+' saved batches · '+info.cases+' cases · '+info.reviews+' reviews.');N('Saved totals.')
  }catch{N('Cloud history unavailable. You can still download decisions.')}finally{B(false)}
 }
 return <><h1>Batch triage</h1>{history&&<p>Private history · {history}</p>}<p>Route fictional payment cases with a trained intent classifier and review rules. Messages stay in this browser. Do not use real customer information.</p>
 <div className="layout equal"><section onDragOver={e=>e.preventDefault()} onDrop={e=>{e.preventDefault();file(e.dataTransfer.files[0])}}>
 <h2><FileUp size={18}/> Import a CSV</h2><p>Drop a file here or choose one. Up to 500 rows, 250 KB.</p>
 <input type="file" aria-label="Case CSV" accept=".csv" onChange={e=>{file(e.target.files?.[0]);e.target.value=''}}/>
 <div className="actions"><button className="primary" onClick={()=>run(Papa.unparse([fields,...sample]))}>Try five sample cases</button><button onClick={()=>save('template',[fields,...sample])}>Get template</button></div>
 <details><summary>Accepted values</summary><p>Status · pending, posted, processing, released, reversed, two captures, unknown<br/>Ledger · consistent, conflict, unavailable<br/>Overdue and investigation · true or false</p></details></section>
 <section><h2>Try one message</h2><p>Use the selected ledger evidence to test a new inquiry.</p>
 <form onSubmit={e=>{e.preventDefault();const values=new FormData(e.currentTarget);run(Papa.unparse([fields,[message,values.get('status'),values.get('ledger'),values.has('late')?'true':'false','false']]))}}>
 <textarea required maxLength={500} aria-label="Customer message" placeholder="Why was I charged twice?" value={message} onChange={e=>M(e.target.value)}/>
 <div className="actions"><select aria-label="Status" name="status">{['two captures','pending','posted','processing','released','reversed','unknown'].map(x=><option key={x}>{x}</option>)}</select><select aria-label="Ledger" name="ledger">{['consistent','conflict','unavailable'].map(x=><option key={x}>{x}</option>)}</select></div>
 <label className="check"><input name="late" type="checkbox"/>Overdue</label><button className="primary">Route message</button></form></section></div>
 {error&&<p role="alert" className="rust">{error}</p>}
 {!!rows.length&&<section><div className="toolbar"><h2>{reviews.length} of {rows.length} routed to review</h2><button onClick={()=>save('triage',rows)}>Export decisions <Download size={14}/></button></div>
 <p>The classifier covers three intents only. Scores below 0.70 trigger review. Scores are uncalibrated. Accuracy requires verified labels.</p>
 <label className="check"><input type="checkbox" checked={only} onChange={()=>O(!only)}/>Only show referrals</label>
 <div className="scroll"><table><thead><tr>{['Row','Intent','Score','Status','Action','Reason'].map(x=><th key={x}>{x}</th>)}</tr></thead><tbody>
 {selected.map(x=><tr key={x.row}><td>{x.row}</td><td>{x.workflow}</td><td>{x.score}</td><td>{x.status}</td><td>{x.action}</td><td>{x.reason}</td></tr>)}</tbody></table></div>
 {location.hostname.endsWith('.chatgpt.site')&&<div className="actions"><button disabled={busy||note.startsWith('Saved')} onClick={persist}>Save counts to private history</button><span>{note}</span></div>}</section>}</>
}
