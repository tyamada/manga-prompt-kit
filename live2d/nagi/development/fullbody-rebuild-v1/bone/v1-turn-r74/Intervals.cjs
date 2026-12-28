const fs=require('node:fs'), assert=require('node:assert/strict')
function read(file){
  const [head,...rows]=fs.readFileSync(file+'.csv','utf8').trim().split(/\r?\n/).map(s=>s.split(','))
  return rows.map(r=>Object.fromEntries(head.map((h,i)=>[h,isNaN(+r[i])?r[i]:+r[i]])))
}
const line=read('lines'), outline=read('outline'), regions=read('regions'), compare=read('compare')
const fields=['fixedWhite','fixedDark','lowerMAE','jawMeanPx','livey','browMismatch','foreheadMismatch']
const table=[['frame','midSeconds','nearestArt','artSeconds',...fields.flatMap(f=>['start','mid','end','midMinusLinear'].map(s=>f+'_'+s))]]
for(let v of [73,74]){
 const l=v===74?line:read('../v1-turn-r73/lines')
 const data=l.map((r,k)=>{
   const z=regions[3*k+v-72], o=outline[3*k+v-72], c=compare[2*k+v-73]
   assert([r,z,o,c].every(q=>q.k===k))
   assert(z.version===v&&o.source===v&&c.version===v)
   return {...r,...z,...o,...c}
 })
 for(let k=1;k<192;k+=2){
   const r=data[k], row=[(k-1)/2,(k/60).toFixed(4),r.id,(k/60+r.offset).toFixed(4)]
   for(const f of fields){
     const a=data[k-1][f],b=r[f],c=data[k+1][f]
     row.push(a,b,c,+(b-(a+c)/2).toFixed(4))
   }
   if(v===74)table.push(row)
 }
 const avg=(a,f)=>+(a.reduce((s,r)=>s+r[f],0)/a.length).toFixed(3)
 for(const a of [data,data.filter(r=>!r.offset)]){
   console.log(v,a.length,...fields.map(f=>avg(a,f)))
 }
}
assert.equal(table.length,97)
fs.writeFileSync('intervals.csv',table.map(r=>r.join(',')).join('\n')+'\n')
