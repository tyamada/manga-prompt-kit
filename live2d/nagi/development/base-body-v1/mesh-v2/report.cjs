const fs=require('fs')
const rows=fs.readFileSync('frames.csv','utf8').trim().split(/\r?\n/).slice(2).map(r=>r.split(',').map((v,i)=>i?Number(v):v))
if(rows.length!==511)throw Error(rows.length)
for(let m of new Set(rows.map(r=>r[0]))){
 const group=rows.filter(r=>r[0]==m)
 if(group.some((r,i)=>r[1]!==i||r[9]||r.some(Number.isNaN)))throw Error(m)
 let peak=i=>group.reduce((a,b)=>a[i]>=b[i]?a:b)
 console.log(m,group.length,'maxRemainingFrame,values',peak(3).slice(1),'overlap,added,change',...[6,7,10].map(i=>peak(i)[i]),'worse',group.filter(r=>r[3]>r[2]).length,'edges',group.at(-1)[3])
}
const base=fs.readFileSync('../mesh-v1/frames.csv','utf8').trim().split(/\r?\n/).slice(2).map(r=>r.split(',').map((v,i)=>i?Number(v):v))
let table=['motion,frame,holesV1,holesV2,overlapV1,overlapV2,addedV1,addedV2,maskChangeV1,maskChangeV2']
for(const [i,r] of rows.entries()){
 const b=base[i];if(b[0]!=r[0]||b[1]!=r[1])throw Error(i)
 table.push([r[0],r[1],...[3,6,7,10].flatMap(k=>[b[k],r[k]])].join(','))
}
fs.writeFileSync('change.csv',table.join('\n')+'\n')
for(let m of new Set(rows.map(r=>r[0]))){
 const group=rows.filter(r=>r[0]==m),before=base.filter(r=>r[0]==m)
 const stats=k=>[group.filter((r,i)=>r[k]<before[i][k]).length,group.filter((r,i)=>r[k]>before[i][k]).length,...[before,group].map(g=>Math.round(g.reduce((sum,r)=>sum+r[k],0)/g.length))]
 console.log(m,'gap',stats(3),'overlap',stats(6),'fill',stats(7),'largest small',Math.max(...group.map(r=>r[13])))
}
