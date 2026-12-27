const fs=require('fs')
function csv(p){const [h,...rows]=fs.readFileSync(p+'.csv','utf8').trim().split(/\r?\n/);const keys=h.split(',');return rows.map(row=>Object.fromEntries(row.split(',').map((v,i)=>[keys[i],isNaN(+v)?v:+v])))}
const c=csv('comparison'),v=csv('validation'),a=csv('references'),idle=csv('idle')
if(c.length!==567||v.length!==567||a.length!==231||idle.length!==57)throw Error([c.length,v.length,a.length,idle.length])
const med=(r,k)=>{let q=r.map(x=>x[k]).sort((a,b)=>a-b);return +((q[(q.length-1)>>1]+q[q.length>>1])/2).toFixed(4)}
const max=(r,k)=>r.reduce((x,y)=>x[k]>=y[k]?x:y)
let out=['motion,frames,exact,near,medianMAE,exactMedianMAE,peakMAE,peakFrame,peakMatch,peakID,medianIoU,stepMAEmax,stepFrame']
for(const n of new Set(c.map(x=>x.motion))){
 const r=c.filter(x=>x.motion===n),exact=r.filter(x=>x.match!=='nearest'),p=max(r,'regionMAE'),s=max(r,'stepMAE')
 out.push([n,r.length,exact.length,r.length-exact.length,med(r,'regionMAE'),med(exact,'regionMAE'),p.regionMAE,p.frame,p.match,p.id,med(r,'regionIoU'),s.stepMAE,s.frame].join(','))
}
console.log(out.join('\n'))
fs.writeFileSync('summary.csv',out.join('\n')+'\n')
console.log('max offset',Math.max(...c.map(q=>Math.abs(q.offsetFrames))),'exact',c.filter(x=>x.match==='exact').length)
if(v.some((x,i)=>x.frame!==i||x.rigDifferences||x.maxVertexDeltaPx>.05||x.maxAlphaDelta||x.visibleFlips||c[i].total!==i))throw Error('validation')
for(let x of c.filter((x,i)=>!i||x.motion!==c[i-1].motion))console.log(x.total,x.motion,x.stepMAE)
