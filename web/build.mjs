import fs from 'node:fs'
import {build} from 'esbuild'
const logs=fs.readFileSync('results/model.jsonl','utf8').trim().split('\n').map(line=>JSON.parse(line))
const variants=['constrained','larger','revised'].map(name=>fs.readFileSync('results/'+name+'.jsonl','utf8').trim().split('\n').map(line=>JSON.parse(line)))
if(variants.some(log=>log.length!==300||log.some((r,i)=>r.issue!==60+Math.floor(i/5)||r.trial!==i%5||r.seed!==logs[300+i].seed))) throw new Error('Mismatched evaluation records')
fs.writeFileSync('web/model.json',JSON.stringify({logs,variants}))
const app=await build({loader:{'.csv':'text'},entryPoints:['web/main.tsx'],bundle:true,minify:true,write:false,legalComments:'inline'})
fs.unlinkSync('web/model.json')
fs.mkdirSync('dist',{recursive:true})
const style=fs.readFileSync('web/style.css','utf8').replace('FONT_DATA',fs.readFileSync('node_modules/@fontsource-variable/inter/files/inter-latin-wght-normal.woff2').toString('base64'))
fs.writeFileSync('dist/index.html','<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>OutcomeBench · Routing lab</title><style>'+style+'</style><div id="root"></div><script>'+app.outputFiles[0].text.replace(/<\/script/gi,'<\\/script')+'</script></html>')
await import('./report-build.mjs')
