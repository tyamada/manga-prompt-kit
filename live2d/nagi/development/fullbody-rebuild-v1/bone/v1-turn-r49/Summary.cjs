const fs=require('fs')
const read=name=>{let [head,...lines]=fs.readFileSync(name+'.csv','utf8').trim().split(/\r?\n/);let keys=head.split(',');return lines.map(l=>Object.fromEntries(l.split(',').map((x,i)=>[keys[i],x===''?null:isNaN(+x)?x:+x])))}
let a=read('locks'),o=read('overall'),b=read('baseline')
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
 let r=o.filter((v,i)=>filter(i));console.log(r.length,mean(r.map(v=>v.xor48)),mean(r.map(v=>v.xor49)),r.filter(v=>v.xor49<v.xor48).length,Math.max(...r.map(v=>v.opaqueToClear)))
}
for(let k of ['natural','half-natural','long-gaps','half-long']){
 let r=read(k);console.log(k,...['clusters','lostClusters','fullyCovered','stillAllLight'].map(f=>r.reduce((v,x)=>v+x[f],0)))}
let html=fs.readFileSync('template.html','utf8')
let data=a.map(x=>[x.lock.slice(9),x.area,x.edgeError,x.errorY,x.width,x.artWidth,x.step,x.widthStep,x.shapeDiff].map(z=>typeof z==='number'?+z.toFixed(3):z))
fs.writeFileSync('index.html',html.replace('/*DATA*/',JSON.stringify(data)).replace('/*REF*/',JSON.stringify(o.map(v=>[v.ref,v.offset]))))
let intervals=['lock,from,to,edgeOffsetChange,widthErrorChange,projectedXStep,projectedWidthStep']
for(let id of ids){
 let r=a.filter(v=>v.lock===id&&v.offset===0)
 for(let j=1;j<r.length;j++){
 let x=r[j-1],y=r[j],qa=x.pairs&&y.pairs,ok=x.samples>x.unmatched&&y.samples>y.unmatched
 intervals.push([id,x.seconds,y.seconds,ok?y.shift-x.shift:'',qa?(y.width-y.artWidth)-(x.width-x.artWidth):'',x.center>=0&&y.center>=0?y.center-x.center:'',x.projectedWidth>=0&&y.projectedWidth>=0?y.projectedWidth-x.projectedWidth:''].join(','))
 }}
fs.writeFileSync('intervals.csv',intervals.join('\n')+'\n')
