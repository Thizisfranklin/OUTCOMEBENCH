import fs from 'node:fs'
import Papa from 'papaparse'
import {build} from 'esbuild'
const studies=[]
function add(file,title,note,count){
 const data=Papa.parse(fs.readFileSync(file,'utf8'),{header:true,skipEmptyLines:true})
 if(data.errors.length||data.data.length!==count)throw Error(file+' failed input checks')
 const groups=new Map()
 for(const r of data.data){
  for(const workflow of ['All workflows',r.workflow||r.flow]){
   const policy=r.policy&&r.workflow?r.policy:r.model+' / '+r.method
   const key=workflow+'|'+policy
   const g=groups.get(key)||{workflow,policy,n:0,review:0,errors:0,matches:0}
   g.n++;g.review+=Number(r.review??r.referred);g.errors+=Number(r.false_close);g.matches+=Number(r.matched)
   if(!Number.isFinite(g.review+g.errors+g.matches))throw Error('Invalid counts')
   groups.set(key,g)
  }
 }
 studies.push({title,note,rows:[...groups.values()]})
}
add('exports/decisions.csv','Original study','12 records, five questions per record and five trials per question. Rules repeat for comparability.',3000)
if(fs.existsSync('v2/evaluation.csv'))add('v2/evaluation.csv','New payment cases','60 new fictional records, one question each. The model receives the workflow. Referral policies are simulations.',960)
fs.writeFileSync('web/report-data.json',JSON.stringify({studies,date:new Date().toISOString().slice(0,10)}))
const result=await build({entryPoints:['web/report.tsx'],bundle:true,minify:true,legalComments:'inline',write:false})
fs.unlinkSync('web/report-data.json')
const page=fs.readFileSync('dist/index.html','utf8').split('<script>')[0].replace('Routing lab','Business report')
fs.writeFileSync('dist/report.html',page+'<script>'+result.outputFiles[0].text.replace(/<\/script/gi,'<\\/script')+'</script></html>')
