const fs=require('fs')
const read=f=>fs.readFileSync(f+'.csv','utf8').trim().split(/\r?\n/).slice(1).map(row=>row.split(',').map((v,i)=>i?Number(v):v))
const [a,b]=['../mesh-v15/',''].map(dir=>read(dir+'frames').slice(1))
const gaps=['motion,frame,seconds,smallV15,smallV16,holesV15,holesV16,beforeV15,beforeV16,hiddenV15,hiddenV16']
const steps=['motion,from,to,gapDelta15,gapDelta16,overlapDelta15,overlapDelta16,addedDelta15,addedDelta16,maskChange15,maskChange16']
let opacity=0
for(const [i,y] of b.entries()){
 const x=a[i]
 if(x[0]!==y[0]||x[1]!==y[1]||y[9]||y[3]>y[2])throw Error(i)
 opacity=Math.max(opacity,Math.abs(x[14]-y[14]),Math.abs(x[15]-y[15]))
 gaps.push([y[0],y[1],(y[1]/30).toFixed(3),...[13,4,2,8].flatMap(k=>[x[k],y[k]])].join(','))
 if(!y[1])continue
 if(b[i-1][0]!==y[0]||b[i-1][1]+1!==y[1])throw Error(i)
 steps.push([y[0],y[1]-1,y[1],...[3,6,7].flatMap(k=>[x[k]-a[i-1][k],y[k]-b[i-1][k]]),x[10],y[10]].join(','))
}
if(b.length!==511||steps.length!==506||opacity>1e-6)throw Error('motion')
if(read('coverage').reduce((s,x)=>s+x[2],0)!==b.reduce((s,x)=>s+x[7],0))throw Error('coverage')
if(!fs.readFileSync('idle.png').equals(fs.readFileSync('../mesh-v15/idle.png')))throw Error('idle')
console.log('max opacity change',opacity)
for(const [name,lines] of [['gap-detail',gaps],['intervals',steps]])fs.writeFileSync(name+'.csv',lines.join('\n')+'\n')
