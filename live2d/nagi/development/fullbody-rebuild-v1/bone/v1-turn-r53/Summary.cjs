const fs=require('fs')
const read=name=>{let [head,...lines]=fs.readFileSync(name+'.csv','utf8').trim().split(/\r?\n/);let keys=head.split(',');return lines.map(l=>Object.fromEntries(l.split(',').map((x,i)=>[keys[i],x===''?null:isNaN(+x)?x:+x])))}
let a=read('locks'),o=read('overall')
if(a.length!==8492||o.length!==193)throw Error('incomplete')
function mean(x){return x.length?+(x.reduce((s,v)=>s+v,0)/x.length).toFixed(4):null}
let ids=a.slice(0,44).map(v=>v.lock)
let res=['lock,rows,measuredX,measuredY,paired,meanErrorX,meanErrorY,meanAbsWidthError,meanShapeDiff,meanAbsStep,maxAbsStep,peakStepSeconds,meanAbsWidthStep,meanAbsWidthErrorStep']
for(let id of ids){
 let r=a.filter(v=>v.lock===id),g=r.filter(v=>v.step!=null).sort((x,y)=>Math.abs(y.step)-Math.abs(x.step)),valid=k=>r.filter(v=>v[k]>=0)
 let p=valid('width'),avg=k=>mean(valid(k).map(v=>v[k])),step=k=>mean(r.filter(v=>v[k]!=null).map(v=>Math.abs(v[k])))
 res.push([id,r.length,valid('edgeError').length,valid('errorY').length,p.length,avg('edgeError'),avg('errorY'),mean(p.map(v=>Math.abs(v.width-v.artWidth))),avg('shapeDiff'),step('step'),Math.abs(g[0].step),g[0].seconds,step('widthStep'),step('widthErrorStep')].join(','))
}
fs.writeFileSync('summary.csv',res.join('\n')+'\n')
for(let filter of [i=>!o[i].offset,i=>i%2===0,i=>i%2===1]){
 let r=o.filter((v,i)=>filter(i));console.log(r.length,mean(r.map(v=>v.xor52)),mean(r.map(v=>v.xor53)),r.filter(v=>v.xor53<v.xor52).length,Math.max(...r.map(v=>v.opaqueToClear)))
}
for(let k of ['natural','half-natural','long-gaps','half-long']){
 let r=read(k);console.log(k,...['clusters','lostClusters','fullyCovered','stillAllLight'].map(f=>r.reduce((v,x)=>v+x[f],0)))}
let html=fs.readFileSync('template.html','utf8')
let lightRows=read("brightness");let data=a.map((x,i)=>[x.lock.slice(9),x.area,x.edgeError,x.errorY,x.width,x.artWidth,x.step,x.widthStep,lightRows[i].lumaRef,lightRows[i].luma53,lightRows[i].change53,x.shapeDiff].map(z=>typeof z==='number'?+z.toFixed(3):z))
fs.writeFileSync('index.html',html.replace('/*DATA*/',JSON.stringify(data)).replace('/*REF*/',JSON.stringify(o.map(v=>[v.ref,v.offset]))))
let intervals=['lock,from,to,edgeOffsetChange,widthErrorChange,projectedXStep,projectedWidthStep']
for(let id of ids){
 let r=a.filter(v=>v.lock===id&&v.offset===0)
 for(let j=1;j<r.length;j++){
 let x=r[j-1],y=r[j],qa=x.pairs&&y.pairs,ok=x.samples>x.unmatched&&y.samples>y.unmatched
 intervals.push([id,x.seconds,y.seconds,ok?y.shift-x.shift:'',qa?(y.width-y.artWidth)-(x.width-x.artWidth):'',x.center>=0&&y.center>=0?y.center-x.center:'',x.projectedWidth>=0&&y.projectedWidth>=0?y.projectedWidth-x.projectedWidth:''].join(','))
 }}
fs.writeFileSync('intervals.csv',intervals.join('\n')+'\n')
const prior=read('../v1-turn-r52/locks')
const header=['lock','metric','matched','mean52','mean53','delta','better','worse','equal']
const changes=[header]
const metrics={
 horizontal:r=>r.samples?r.edgeError:null,
 vertical:r=>r.vertical?r.errorY:null,
 shape:r=>r.shapeDiff>=0?r.shapeDiff:null,
 width:r=>r.pairs?Math.abs(r.width-r.artWidth):null,
 widthStep:r=>r.widthErrorStep===null?null:Math.abs(r.widthErrorStep)
}
for(let id of [...ids,'All']){
 for(let [what,f] of Object.entries(metrics)){
 let p=[],q=[],better=0,worse=0
 for(let i=0;i<a.length;i++){
 if(id!=='All'&&a[i].lock!==id)continue
 if(a[i].lock!==prior[i].lock||a[i].half!==prior[i].half||a[i].ref!==prior[i].ref)throw Error('wrong ref')
 let x=f(prior[i]),y=f(a[i]);if(x===null||y===null)continue
 p.push(x);q.push(y);if(x>y)better++;if(x<y)worse++
 }
 changes.push([id,what,p.length,mean(p),mean(q),+(mean(q)-mean(p)).toFixed(4),better,worse,p.length-better-worse])
 }}
fs.writeFileSync('paired.csv',changes.map(v=>v.join(',')).join('\n')+'\n')
const light=read('brightness')
if(light.length!==a.length||light.some((v,i)=>v.lock!==a[i].lock||v.half!==a[i].half))throw Error('luma')
let br=['lock,frames,error52,error53,change52,change53,exactIntervalCount,intervalError52,intervalError53']
for(let id of [...ids,'All']){
 let list=light.filter(v=>id==='All'||v.lock===id),valid=list.filter(v=>v.pixels),steps=valid.filter(v=>v.change52!==null)
 let intervals=[[],[]]
 for(let lock of (id==='All'?ids:[id])){
 let seq=list.filter(v=>v.lock===lock&&v.offset===0)
 for(let j=1;j<seq.length;j++){
 let x=seq[j-1],y=seq[j];if(!x.pixels||!y.pixels)continue
 for(let i=0;i<2;i++){let key='luma'+(52+i);intervals[i].push(Math.abs(y[key]-x[key]-y.lumaRef+x.lumaRef))}
 }}
 br.push([id,valid.length,...[52,53].map(z=>mean(valid.map(v=>Math.abs(v['luma'+z]-v.lumaRef)))),...[52,53].map(z=>mean(steps.map(v=>Math.abs(v['change'+z])))),intervals[0].length,...intervals.map(mean)].join(','))
}
fs.writeFileSync('light-summary.csv',br.join('\n')+'\n')
