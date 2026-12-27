const fs=require('fs'),assert=require('assert')
function read(f){let [h,...r]=fs.readFileSync(f+'.csv','utf8').trim().split(/\r?\n/);return r.map(s=>Object.fromEntries(s.split(',').map((v,i)=>[h.split(',')[i],v])))}
let rows=read('cheeks')
assert(rows.length===194)
for(let s of ['L','R']){
 let a=rows.filter(r=>r.side===s&&+r.offset===0)
 assert(a.length===35)
 console.log(s,['oldDifference','newDifference','oldLowDifference','newLowDifference'].map(k=>(a.reduce((sum,r)=>sum+Number(r[k]),0)/35).toFixed(2)))
}
let sep=read('separation'),c=0
for(let i=0;i<97;i++)for(let side of ['L','R']){
 let [a,b,d]=sep.filter(r=>+r.frame===i&&r.side===side)
 if(b.area!==d.area)c++
}
console.log('separation changes',c)
console.log(read('changes').filter(v=>+v.changedFrames).map(v=>v.mesh))
const result=Array.from({length:97},(_,i)=>['L','R'].map(s=>{
 const r=rows.find(v=>+v.frame===i&&v.side===s)
 return [r.oldDifference,r.newDifference]
}))
fs.writeFileSync('cheeks.js','const cheekStats='+JSON.stringify(result)+';\n')
