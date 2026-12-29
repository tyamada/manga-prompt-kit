const fs=require('fs')
function read(n){let [h,...r]=fs.readFileSync(n+'.csv','utf8').trim().split(/\r?\n/);return r.map(l=>Object.fromEntries(l.split(',').map((v,i)=>[h.split(',')[i],v===''?null:isNaN(+v)?v:+v])))}
const length=read("length"),layers=read("layers"),b=read("boundary")
if(length.length!==4246||b.length!==1158)throw Error("partial")
const ids=[...new Set(length.map(r=>r.lock))]
let report=['lock,minArc,minSec,maxArc,maxSec,rangePct,maxHalfStep,toSec,minChord,maxChord,minHeight,maxHeight,bodyMin,bodyMax,tipMin,tipMax,maxFullStep,toFrameSec'],points=['lock,half,arc,chord,body,tip,joinDistance,x,y']
const fix=x=>+x.toFixed(3),sum=(r,key)=>r.reduce((a,x)=>a+x[key],0)
for(let id of ids){
 let g=layers.filter(r=>r.lock===id&&r.arc)
 if(!g.length)continue
 let vals=[]
 for(let i=1;i<192;i++){
 let [a,t]=g.filter(r=>r.half===i)
 let chord=Math.hypot(a.firstX-t.lastX,a.firstY-t.lastY),join=Math.hypot(a.lastX-t.firstX,a.lastY-t.firstY)
 let v=a.arc+t.arc
 vals.push({v,i,chord,body:a.arc,tip:t.arc,step:i===1?0:Math.abs(v-vals.at(-1).v),full:i%2||i<4?0:Math.abs(v-vals.at(-2).v)})
 points.push([id,i,v,chord,a.arc,t.arc,join,t.lastX,t.lastY].join(','))
 }
 let ranks=k=>[...vals].sort((a,b)=>a[k]-b[k]),lo=ranks("v")[0],hi=ranks("v").at(-1),j=ranks("step").at(-1),f=ranks("full").at(-1)
 let height=length.filter(r=>r.lock===id&&r.half>0&&r.half<192).map(r=>r.maskHeight)
 report.push([id,...[lo.v,lo.i/60,hi.v,hi.i/60,100*(hi.v/lo.v-1),j.step,j.i/60,ranks("chord")[0].chord,ranks("chord").at(-1).chord,Math.min(...height),Math.max(...height),...['body','tip'].flatMap(k=>[ranks(k)[0][k],ranks(k).at(-1)[k]]),f.full,f.i/60].map(fix)].join(','))
}
fs.writeFileSync("track.csv",points.join('\n')+'\n')
fs.writeFileSync("ranges.csv",report.join('\n')+'\n')
let data=['region,sample,source,n,roughness,kinkPercent,matchedPercent,distance,step']
for(let region of ['forehead','leftCheek','rightCheek'])for(let sample of ['exact','all'])for(let source of [0,1]){
 let p=b.filter(r=>r.region===region&&r.source===source&&(sample==='all'||!r.offset)),n=sum(p,'n')
 data.push([region,sample,source,n,...[sum(p,'roughSum')/n,sum(p,'kinks')/n*100,sum(p,'matched')/n*100,sum(p,'offsetSum')/sum(p,'matched'),sum(p,'stepSum')/sum(p,'steps')].map(x=>isNaN(x)?'':fix(x))].join(','))
 if(!source||sample!=='exact')continue
 console.log(region,p.sort((a,b)=>b.kinks/b.n-a.kinks/a.n).slice(0,4).map(r=>[r.half,fix(r.kinks/r.n*100),r.x,r.y]))
}
fs.writeFileSync("border-summary.csv",data.join('\n')+'\n')
