const fs=require('fs')
const rows=fs.readFileSync('frames.csv','utf8').trim().split(/\r?\n/).slice(2).map(r=>r.split(',').map((v,i)=>i?Number(v):v))
if(rows.length!==511)throw Error(rows.length)
for(let m of new Set(rows.map(r=>r[0]))){
 const group=rows.filter(r=>r[0]==m)
 if(group.some((r,i)=>r[1]!==i||r[9]||r.some(Number.isNaN)))throw Error(m)
 let peak=i=>group.reduce((a,b)=>a[i]>=b[i]?a:b)
 console.log(m,group.length,'maxRemainingFrame,values',peak(3).slice(1),'overlap,added,change',...[6,7,10].map(i=>peak(i)[i]),'worse',group.filter(r=>r[3]>r[2]).length,'edges',group.at(-1)[3])
}
