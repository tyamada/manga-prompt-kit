const fs=require("node:fs"),assert=require("node:assert/strict");
function csv(name,n){
 const [head,...lines]=fs.readFileSync(name+'.csv','utf8').trim().split(/\r?\n/);
 if(n!==undefined)assert.equal(lines.length,n,name);
 const fields=head.split(',');
 return lines.map(s=>{const values=s.split(',');return Object.fromEntries(fields.map((f,i)=>[f,values[i]]))});
}
const sum=(a,k)=>a.reduce((s,v)=>s+Number(v[k]),0);
const still=csv('validation',567),idle=still.filter(v=>v.idlePixelDiff!=='-1');
assert.equal(idle.length,56);
assert.equal(sum(idle,'idlePixelDiff'),0);
for (const k of ['rigDifferences','visibleFlips'])assert.equal(sum(still,k),0);
for(const x of csv('full-height',97))assert.ok(+x.y57===46&&+x.alphaMaskDifference===0);
const guard=csv('guard',663);
for(const k of ['unexpectedBeyondTolerance','maxOtherVertexPx','maxOpacityDelta','drawOrderInversions'])assert.equal(sum(guard,k),0);
assert.equal(sum(csv('between',3962),'visibleFlips'),0);
for(const name of ['natural','half-natural','long-gaps','half-long']){
 const rows=csv(name,name.startsWith('half')?192:194);
 assert.equal(sum(rows,'fullyCovered'),0);console.log(name,sum(rows,'clusters'));
}
const layers=csv('audit/layers',965),singles=csv('audit/frames',579);
for(const g of ['bang57','short57','long57','solo','side']){
 const a=layers.filter(x=>x.group===g);
 assert.equal(a.length,193);assert.ok(a.every((v,i)=>+v.k===i));
 assert.equal(sum(a,'smallAtBoth'),0);assert.equal(sum(a,'skin16'),0);
 if(g.endsWith('56')){
 const b=singles.filter(x=>x.group===g);
 assert.equal(b.length,193);assert.ok(b.every((v,i)=>+v.k===i&&+v.area>0));
 assert.equal(sum(b,'smallGroups'),sum(a,'linkToLarger'));
 }
}
csv('audit/remaining',0);
const seam=csv('seam',386);assert.equal(sum(seam,'hiddenSkin'),0);
for(const exact of [true,false]){
 const a=seam.filter(v=>(+v.offset===0)===exact);
 assert.equal(a.length,exact?70:316);assert.ok(sum(a,'red57')<sum(a,'red56'));
 console.log(exact,sum(a,'red56'),sum(a,'red57'));
}
const base=csv('../v1-turn-r56/continuity',24);
const updated=csv('continuity',24);
for(const v of updated){
 const before=base.find(x=>x.mesh===v.mesh);
 assert.equal(+before.step56,+v.step56);
 assert.ok(+v.step57<=+v.step56&&+v.accel57<=+v.accel56);
}
for(const rev of [56,57]){
 const a=csv('tracks'+rev,24*193);
 for(const v of updated)assert.ok(a.filter(x=>x.mesh===v.mesh).every((x,i)=>+x.k===i&&Number.isFinite(+x.step)));
}
const config=JSON.parse(fs.readFileSync('viewer/Nagi.model3.json')).FileReferences;
for(const name of [config.Moc,...config.Textures,...Object.values(config.Motions).flat().map(x=>x.File)])assert.ok(fs.statSync('viewer/'+name).size>0);
const revs=csv('flicker',382);
for(const field of ['toggle','softEdgeReverse','alphaReverse']){
 const [u,v]=[56,57].map(r=>sum(revs.filter(x=>+x.rev===r),field));
 console.log(field,u,v);
}
for(const motion of ['turn-v3','all']){
 const read=base=>JSON.parse(fs.readFileSync(base+'viewer/'+motion+'.motion3.json'));
 const prev=read('../v1-turn-r56/'),now=read('');
 const keys=csv('curves',97);
 for(const id of ['ParamLockShortEar_R','ParamLockShortSide_R']){
 const dst=prev.Curves.find(c=>c.Id===id).Segments;
 for(const f of [7,16,41,65,67,78])dst[1+3*(f+(motion==='all'?1:0))]=+keys[f][id];
 }
 assert.deepEqual(now,prev);
}
for(const f of ['Nagi.moc3','atlas.png','face.png'])assert.ok(fs.readFileSync('viewer/'+f).equals(fs.readFileSync('../v1-turn-r56/viewer/'+f)));
console.log('OK');
