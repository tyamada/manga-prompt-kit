const fs=require('fs')
function read(n){let [h,...r]=fs.readFileSync(n+'.csv','utf8').trim().split(/\r?\n/);return r.map(l=>Object.fromEntries(l.split(',').map((v,i)=>[h.split(',')[i],v===''?null:isNaN(+v)?v:+v])))}
const a=read('length'),t=read('track'),rows=['lock,minY,minTime,maxY,maxTime,range,rootRange,relativeRange,stepMax,from,to,dy,halfStepMax,halfEnd']
const ids=[...new Set(t.map(v=>v.lock))]
const diff=l=>Math.max(...l)-Math.min(...l)
for(let id of ids){
 const p=t.filter(v=>v.lock===id)
 for(const r of p)r.root=a.find(v=>v.lock===id&&r.half===v.half).rootY
 let u=p.slice().sort((a,b)=>a.y-b.y)
 function step(l){return l.slice(1).map((r,i)=>({y:r.y-l[i].y,k:r.half})).sort((x,y)=>Math.abs(y.y)-Math.abs(x.y))[0]}
 const s=step(p.filter(r=>r.half%2===0)),h=step(p)
 rows.push([id,...[u[0].y,u[0].half/60,u.at(-1).y,u.at(-1).half/60,diff(p.map(r=>r.y)),diff(p.map(r=>r.root)),diff(p.map(r=>r.y-r.root)),Math.abs(s.y),(s.k-2)/60,s.k/60,s.y,Math.abs(h.y),h.k/60].map(v=>+v.toFixed(2+1))].join(','))
}
fs.writeFileSync('height.csv',rows.join('\n')+'\n')
