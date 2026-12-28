const fs=require('fs'),assert=require('assert')
function csv(name){const [head,...rows]=fs.readFileSync(name+'.csv','utf8').trim().split(/\r?\n/),keys=head.split(',');return rows.map(r=>Object.fromEntries(r.split(',').map((v,i)=>[keys[i],isNaN(+v)?v:+v])))}
const data=csv('regions');assert.equal(data.length,5070)
const mean=(r,k)=>(r.reduce((s,a)=>s+a[k],0)/r.length).toFixed(3)
let output=['part,version,subset,iou,edgeMiss2,positionError,axisError,step,peakStep,peakAt']
for(const p of new Set(data.map(x=>x.part)))for(const v of ['art','r78','r79']){
 const r=data.filter(x=>x.part===p&&x.version===v)
 for(const [k,g] of [['all',r],['frames',r.filter(x=>x.sample%2===0)],['mid',r.filter(x=>x.sample%2===1)],['exact',r.filter(x=>!x.offset60)]]){
  const peak=g.reduce((a,b)=>a.step>b.step?a:b)
  const line=[p,v,k,...['iou','edgeMiss2','positionError','axisError','step'].map(key=>mean(g,key)),peak.step,peak.seconds].join(',')
  if(k==='all'&&v!=='art')console.log(line)
  output.push(line)
 }
}
fs.writeFileSync('summary.csv',output.join('\n')+'\n')
const diff=(x,y)=>((x-y+990)%180)-90;
const pairs=['interval,part,version,start,mid,end,travel,midDeviation,angleBend,artTravel,stepError,axisStepError,widthStepError']
for(const part of new Set(data.map(x=>x.part))){
 const ref=data.filter(r=>r.part===part&&r.version==='art'&&!r.offset60)
 assert.equal(ref.length,32)
 function at(i){
  const l=ref.filter(r=>r.sample<=i).at(-1),h=ref.find(r=>r.sample>=i)
  const u=(i-l.sample)/Math.max(1,h.sample-l.sample)
  return {x:l.x+(h.x-l.x)*u,y:l.y+(h.y-l.y)*u,angle:l.axisDeg+diff(h.axisDeg,l.axisDeg)*u,width:l.effectiveWidth+(h.effectiveWidth-l.effectiveWidth)*u}
 }
 for(const v of ['r78','r79']){
  const rows=data.filter(x=>x.part===part&&x.version===v)
  assert.equal(rows.length,169)
  for(let i=0;i<168;i+=2){
   const [a,b,c]=rows.slice(i,i+3),l=at(i),h=at(i+2)
   const metrics=[Math.hypot(c.x-a.x,c.y-a.y),Math.hypot(b.x-(a.x+c.x)/2,b.y-(a.y+c.y)/2),
    Math.abs(diff(b.axisDeg,a.axisDeg+diff(c.axisDeg,a.axisDeg)/2)),Math.hypot(h.x-l.x,h.y-l.y),
    Math.hypot(c.x-a.x-h.x+l.x,c.y-a.y-h.y+l.y),Math.abs(diff(c.axisDeg-a.axisDeg,h.angle-l.angle)),Math.abs(c.effectiveWidth-a.effectiveWidth-h.width+l.width)]
   pairs.push([i/2,part,v,a.seconds,b.seconds,c.seconds,...metrics.map(x=>x.toFixed(4))].join(','))
  }
 }
}
fs.writeFileSync('intervals.csv',pairs.join('\n')+'\n')
if(process.argv.includes('--check')){
 const g=csv('guard'),v=csv('validation'),b=csv('between')
 assert(g.length===1133&&v.length===567&&b.length===3962)
 assert(g.every(r=>!r.unexpected))
 assert(v.every(r=>!r.rigDifferences&&!r.visibleFlips&&r.maxVertexDeltaPx<.05&&!r.maxAlphaDelta&&r.idlePixelDiff<=0))
 assert(b.every(r=>!r.visibleFlips))
 const f=JSON.parse(fs.readFileSync('viewer/Nagi.model3.json')).FileReferences
 for(const p of [f.Moc,...f.Textures])assert(fs.statSync('viewer/'+p).size>0)
 for(const p of ['curves.csv','offsets.csv',...Object.values(f.Motions).flat().map(x=>'viewer/'+x.File)])
 assert(fs.readFileSync(p).equals(fs.readFileSync('../v1-fit-r78/'+p)),p)
 console.log('OK',Math.max(...v.map(r=>r.maxVertexDeltaPx)))
}

const compact=data.map(r=>[r.reference,r.offset60,r.iou,r.positionError,r.axisError,r.edgeMiss2,r.x,r.y,r.axisDeg,r.effectiveWidth])
const html=fs.readFileSync('inspect.template','utf8').replace('/*DATA*/',JSON.stringify(compact))
fs.writeFileSync('index.html',html)
