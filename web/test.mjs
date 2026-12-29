import test from 'node:test'
import assert from 'node:assert/strict'
import {parseCases,fields,sample,classify} from './batch.mjs'
import questions from '../data/questions.json' with {type:'json'}
test('three-class intent check',()=>{
 let count=0
 Object.values(questions).forEach((group,i)=>group.forEach(q=>{count+=+(classify(q).workflow===['Duplicate','Pending','Refund'][i])}))
 assert.equal(count,119)
})
test('safe batches',()=>{
 const input=[fields,...sample].join('\n')
 const r=parseCases(input)
 assert.equal(r.filter(x=>x.action==='review').length,3)
 assert.equal(parseCases(input.replace(sample[0][0],'"No details, abcxyz"'))[0].action,'review')
 assert.throws(()=>parseCases(input.replace('ledger','address')))
 assert.throws(()=>parseCases(input.replace('conflict','bad state')))
 assert.throws(()=>parseCases([fields,...Array(501).fill(sample[0])].join('\n')))
 assert.equal(Object.hasOwn(r[0],'message'),false)
})
