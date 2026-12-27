const fs=require('fs'),assert=require('assert');
const old='../v1-turn-r9/';
function read(f){let [h,...rows]=fs.readFileSync(f+'.csv','utf8').trim().split(/\r?\n/);h=h.split(',');return rows.map(r=>Object.fromEntries(r.split(',').map((v,i)=>[h[i],v])))}
function save(f,rows){fs.writeFileSync(f+'.csv',[Object.keys(rows[0]),...rows.map(Object.values)].join('\n')+'\n')}
const mean=a=>(a.reduce((s,v)=>s+Number(v),0)/a.length).toFixed(3);
const max=(a,k)=>Math.max(...a.map(r=>+r[k]));
const a=read(old+'frames'),b=read('frames');
assert.equal(b.length,97);
function hair(path,t){return (100*read(path+'neck').filter(r=>r.total===t&&/Hair|Under_(Side)?Back/.test(r.id)).reduce((n,r)=>n+Number(r.countInNeckBox),0)/2048).toFixed(2)}
const tips=read(process.argv[2]+'/pixeltracks').filter(r=>r.name==='Chin');
const anchors=read('../v1-fit/anchors').filter(r=>r.motion==='turn-v3'&&r.joint==='chin');
let changes=b.map(({total,seconds,id,offset,headMAE},i)=>{
 const p=a[i],m=anchors.find(r=>r.total===total),q=tips.find(r=>r.total===total);
 assert.deepEqual([total,seconds,id,offset],[p.total,p.seconds,p.id,p.offset]);
 return {total,seconds,id,offset,old:p.headMAE,now:headMAE,change:(headMAE-p.headMAE).toFixed(3),oldHairPct:hair(old,total),hairPct:hair('',total),tipX:q.tipX,tipY:q.tipY,tipDelta:Math.hypot(m.meshX-q.tipX,m.meshY-q.tipY)}
});
save('changes',changes);
let table=[];
for(let k of Object.keys(b[0]).slice(4)){
 let avg=(c,exact)=>mean(c.filter(r=>r[k]!==''&&(!exact||r.offset==='0')).map(r=>r[k]));
 table.push({region:k,before:avg(a,false),after:avg(b,false),beforeExact:avg(a,true),afterExact:avg(b,true)})
}
save('summary',table);console.log(fs.readFileSync('summary.csv','utf8'));
for(let c of [changes,changes.filter(r=>r.offset==='0')])console.log(c.length,c.filter(r=>r.change<0).length,c.filter(r=>r.change>0).length,c.filter(r=>r.oldHairPct>10).length,c.filter(r=>r.hairPct>10).length,max(c,'tipDelta'));
for(let path of [old,'']){
 let e=read(path+'eyes').filter(r=>r.artX);
 for(let k of ['artBand','modelBand'])console.log(k,e.length,e.map(r=>+r[k]).sort((x,y)=>x-y)[e.length>>1],mean(e.map(r=>Math.abs(r.artBand-r.modelBand))));
}
for(let k of ['change','now','hairPct'])console.log(k,changes.find(r=>+r[k]===max(changes,k)).seconds,max(changes,k))
for(let c of [a,b])console.log('step',c.find(r=>+r.headStep===max(c,'headStep')).seconds,max(c,'headStep'));
let v=read('validation'),w=read('between'),p=read('preserve');
console.log(v.length,w.length,p.length,v.filter(r=>r.idlePixelDiff>=0).length,max(v,'idlePixelDiff'),max(v,'rigDifferences'),max(v,'visibleFlips'),max(w,'visibleFlips'),max(p,'chinTipDeltaPx'),max(p.filter(r=>r.total<398||r.total>494),'maxDeltaPx'),max(read('../v1-fit/joints'),'maxLengthErrorCm'));
assert.equal(v.length,567);assert.equal(w.length,3962);assert.equal(p.length,567);
assert.equal(v.filter(r=>r.idlePixelDiff>=0).length,56);
for(let [set,key] of [[v,'idlePixelDiff'],[v,'rigDifferences'],[v,'visibleFlips'],[w,'visibleFlips']])assert.equal(max(set,key),0,key);
let outside=p.filter(r=>r.total<398||r.total>494);
assert(max(outside,'maxDeltaPx')<.0001);
assert.equal(max(outside,'maxOpacityChange'),0);
assert.equal(max(outside,'changedOrders'),0);
assert(max(read('../v1-fit/joints'),'maxLengthErrorCm')<.000026);
for(let file of fs.readdirSync('viewer').filter(f=>!f.endsWith('.moc3')))assert(fs.readFileSync('viewer/'+file).equals(fs.readFileSync('../v1-turn-r9/viewer/'+file)));
console.log("PASS");
function outline(path){
 const rows=read(path+'boundary'),layers=read(path+'layers');
 return b.map(({total})=>{
  const r=rows.filter(p=>p.total===total && [120,128,135,142].includes(+p.y));
  const errors=[];
  for(let p of r.filter(x=>x.source==='art')){
   const q=r.find(x=>x.source==='model'&&x.y===p.y);
   for(let k of ['skinLeft','skinRight'])if(p[k]&&q[k])errors.push(Math.abs(+p[k]-q[k]));
  }
  const m=layers.find(x=>x.total===total&&x.id==='Brow_R');
  return {border:mean(errors),brow:(100*m.visibleArea/m.area).toFixed(2)}
 });
}
const c1=outline(old),c2=outline('');
let detail=b.map(({total,seconds,id,offset},i)=>{
 let data={total,seconds,id,offset};
 for(let k of ['fringe','browR','jawMAE','headStep']){
  data[k+'Before']=a[i][k];data[k+'After']=b[i][k];
 }
 return {...data,edgeBefore:c1[i].border,edgeAfter:c2[i].border,browPctBefore:c1[i].brow,browPctAfter:c2[i].brow};
});
save('detail',detail);
for(let k of ['border','brow'])console.log(k,mean(c1.map(x=>x[k])),mean(c2.map(x=>x[k])));
for(let k of ['fringe','browR','jawMAE','headStep'])console.log(k,detail.filter(r=>+r[k+'Before']>+r[k+'After']).length);
for(let c of [a,b])console.log('end',mean(c.slice(-4).map(x=>x.headStep)),max(c.slice(-4),'headStep'));
for(let k of ["chinChanges","longChanges","neckChanges"])assert.equal(max(p,k),0,k);
const seams=read('seams');
assert.equal(seams.length,97);
assert(max(p,'lowestDeltaPx')<0.001);assert(max(changes.map(r=>({height:Math.abs(+r.tipY-147.658)})),'height')<0.001);
assert.equal(max(p,'chinTipDeltaPx'),0);assert(p.every(r=>+r.changedMeshes===+r.eyeChanges));
assert.equal(max(p.filter(r=>+r.total===398||+r.total===494),'maxDeltaPx'),0);
assert.equal(max(p,'changedOrders'),0);
for(const k of Object.keys(seams[0]).slice(1))console.log(k,mean(seams.map(r=>r[k])));
const snapshot=detail.map((x,i)=>[changes[i].old,changes[i].now,x.fringeBefore,x.fringeAfter,x.edgeBefore,x.edgeAfter,x.browRBefore,x.browRAfter,x.headStepBefore,x.headStepAfter,seams[i].oldPeaks,seams[i].newPeaks,x.browPctBefore,x.browPctAfter,x.jawMAEBefore,x.jawMAEAfter]);
fs.writeFileSync('metrics.js','const metrics='+JSON.stringify(snapshot)+';\n');
