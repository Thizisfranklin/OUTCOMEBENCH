import Papa from 'papaparse'
import model from '../v2/intent.json' with {type:'json'}
import matrix from '../results/triage.json' with {type:'json'}

export const fields=['message','status','ledger','overdue','investigation']
export const sample=[
 ['I have been charged twice','two captures','consistent','false','false'],
 ['My refund is missing','processing','consistent','true','false'],
 ['Why is my card payment pending?','pending','consistent','false','false'],
 ['When will the refund arrive?','posted','conflict','false','false'],
 ['My card payment is pending','released','consistent','false','false']]
export function classify(message){
 const words=message.toLowerCase().match(/[a-z0-9]+/g)||[]
 const count=new Map()
 for(const term of [...words,...words.slice(1).map((w,i)=>words[i]+' '+w)]){
  if(Object.hasOwn(model.features,term))count.set(term,(count.get(term)||0)+1)
 }
 const vector=[...count].map(([k,n])=>[model.features[k],model.features[k][0]*n])
 const norm=Math.hypot(...vector.map(x=>x[1]))||1
 const scores=model.bias.map((b,i)=>Math.exp(b+vector.reduce((s,[f,n])=>s+f[i+1]*n/norm,0)))
 const max=Math.max(...scores)
 return {workflow:model.labels[scores.indexOf(max)],confidence:max/scores.reduce((s,v)=>s+v,0)}
}
export function parseCases(csv){
 if(csv.length>250000)throw Error('Limit the CSV to 250 KB.')
 const parsed=Papa.parse(csv.replace(/^\uFEFF/,''),{skipEmptyLines:'greedy',delimiter:','})
 const [header,...rows]=parsed.data
 if(parsed.errors.length||!header||JSON.stringify(header)!==JSON.stringify(fields))throw Error('Use the five template headers in order. Quote messages containing commas.')
 if(!rows.length||rows.length>500)throw Error('Use between 1 and 500 cases.')
 return rows.map((row,i)=>{
  const [message,status,ledger,overdue,investigation]=row.map(x=>x.trim())
  if(row.length!==5||!message||message.length>500||![overdue,investigation].every(x=>['true','false'].includes(x)))throw Error('Check line '+(i+2)+'. Use true or false for both flags and a message of 1–500 characters.')
  const {workflow,confidence}=classify(message)
  const entry=matrix.find(({evidence:e})=>e.workflow===workflow&&e.status===status&&e.ledger===ledger&&e.overdue===JSON.parse(overdue)&&e.investigation===JSON.parse(investigation))
  if(!entry)throw Error('Unknown status or ledger on line '+(i+2)+'. See the accepted values.')
  const weak=confidence<.7
  const action=weak?'review':entry.action
  const reason=[...(weak?['Uncertain intent']:[]),...entry.reasons].join(' / ')||'Consistent status'
  return {row:i+1,workflow,score:confidence.toFixed(3),status,ledger,overdue,investigation,action,reason}
 })
}
