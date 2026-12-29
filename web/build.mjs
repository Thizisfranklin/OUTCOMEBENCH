import fs from 'node:fs'
import {build} from 'esbuild'
const logs=fs.readFileSync('results/model.jsonl','utf8').trim().split('\n').map(line=>JSON.parse(line))
fs.writeFileSync('web/model.json',JSON.stringify(logs))
const app=await build({entryPoints:['web/main.tsx'],bundle:true,minify:true,write:false,legalComments:'inline'})
fs.unlinkSync('web/model.json')
fs.mkdirSync('dist',{recursive:true})
const style=fs.readFileSync('web/style.css','utf8')
fs.writeFileSync('dist/index.html','<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>OutcomeBench · Routing lab</title><style>'+style+'</style><div id="root"></div><script>'+app.outputFiles[0].text.replace(/<\/script/gi,'<\\/script')+'</script></html>')
