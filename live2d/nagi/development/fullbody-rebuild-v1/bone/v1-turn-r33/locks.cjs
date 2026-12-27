const fs=require('fs'),assert=require('assert')
const [header,...lines]=fs.readFileSync('locks.csv','utf8').trim().split(/\r?\n/)
const rows=lines.map(line=>Object.fromEntries(line.split(',').map((v,i)=>[header.split(',')[i],v])))
assert(rows.length===388)
const fields=['maskDiff','rootDiff','tipDiff','rgbMAE','rootRgbMAE','earSkinDiff','earCovered','earVisible','splitRows']
const data=Array.from({length:97},(_,i)=>{
 assert(fs.existsSync('locks/'+i+'.png'))
 return ['L','R'].map(side=>[32,33].map(v=>{
 const r=rows.find(l=>+l.frame===i&&l.side===side&&+l.version===v)
 return fields.map(k=>r[k]||'—')
 }))
})
fs.writeFileSync('locks.js','const lockData='+JSON.stringify(data)+';\n')
let csv=['group,version,N,'+fields.join(',')]
for(let set of ['same','turnR','turnL','all'])for(let v of [32,33]){
 let sample=rows.filter(r=>+r.version===v&&(set==='all'||(+r.offset===0&&(set==='same'||(set==='turnR'?r.side==='R'&&+r.frame>11&&+r.frame<36:r.side==='L'&&+r.frame>61&&+r.frame<83)))))
 csv.push([set,v,sample.length,...fields.map(k=>{
 let a=sample.filter(r=>r[k]!=='')
 return (a.reduce((s,r)=>s+Number(r[k]),0)/a.length).toFixed(3)
 })].join(','))
}
fs.writeFileSync('locks-summary.csv',csv.join('\n')+'\n')
console.log(csv.join('\n'))
