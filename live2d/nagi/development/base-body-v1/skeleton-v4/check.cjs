const fs=require('fs')
for(let dir of ['../skeleton-v3/','']){
 let rows=fs.readFileSync(dir+'coverage.csv','utf8').trim().split('\n').slice(1).map(x=>x.split(','))
 for(let re of [/^(Thumb|Index|Middle|Ring|Little)/,/^Toe/,/^(Wrist|Palm|Elbow|Shoulder|Knee|Ankle|Hip)/]){
 let set=rows.filter(r=>re.test(r[1]))
 let sum=i=>set.reduce((s,r)=>s+Number(r[i]),0)
 console.log(dir,re,sum(2),sum(3),set.filter(r=>+r[2]>0).length)
 }
}
const j=require('./skeleton.json').j,v1=require('../skeleton-v3/skeleton.json').j
const read=file=>fs.readFileSync(file+'.csv','utf8').trim().split('\n').slice(1).map(r=>r.split(','))
const max=(rows,i)=>Math.max(...rows.map(r=>Math.abs(+r[i])))
const avg=(rows,i)=>rows.reduce((s,r)=>s+r[1]*r[i],0)/98
const summary=read('summary'),bl=read('readback'),pts=read('projection')
let change=0
for(let [n,o] of Object.entries(j)){
 if(o.cm!==v1[n].cm||o.parent!==v1[n].parent)throw Error(n)
 if(o.parent)change=Math.max(change,Math.abs(o.cm-Math.hypot(...o.p.map((q,i)=>q-j[o.parent].p[i]))))
}
if(bl.length!==90||pts.length!==728||change>1e-10||max(bl,4)>0||max(bl,3)>.001)throw Error('verify')
console.log('mean',...['../skeleton-v3/projection','projection'].map(f=>read(f).filter(r=>r[7]&&/^(Wrist|Palm|Hip|Shoulder|Elbow|Ankle|Knee)\./.test(r[1])).reduce((s,r)=>s+Number(r[7]),0)/98),'bone',change,'rotation',max(pts,10),'Blender',max(bl,3),'gap',max(bl,4))
