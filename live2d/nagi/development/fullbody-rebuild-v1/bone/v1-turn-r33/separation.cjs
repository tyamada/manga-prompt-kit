const fs=require('fs'),assert=require('assert')
const rows=fs.readFileSync('separation.csv','utf8').trim().split(/\r?\n/).slice(1).map(l=>l.split(','))
assert(rows.length===582)
const stats=Array.from({length:97},(_,i)=>['L','R'].map(side=>['art','32','33'].map(ver=>{
 const r=rows.filter(v=>+v[0]===i&&v[2]===ver&&v[3]===side)
 assert(r.length===1)
 return +r[0][5]
})))
fs.writeFileSync('separation.js','const splits='+JSON.stringify(stats)+';\n')
for(const k of [0,1]){
 const a=stats.filter((_,i)=>+rows[i*6][1]===0).map(s=>s[k])
 assert(a.length===35)
 console.log(k,[1,2].map(j=>a.reduce((sum,v)=>sum+Math.abs(v[j]-v[0]),0)/35))
 console.log(stats.map((s,i)=>[i,s[k][2]]).filter(v=>v[1]>0))
}
