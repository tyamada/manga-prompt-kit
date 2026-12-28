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
for(const x of csv('full-height',97))assert.ok(+x.y56===46&&+x.alphaMaskDifference===0);
const guard=csv('guard',663);
for(const k of ['unexpectedBeyondTolerance','maxOtherVertexPx','maxOpacityDelta','drawOrderInversions'])assert.equal(sum(guard,k),0);
assert.equal(sum(csv('between',3962),'visibleFlips'),0);
for(const name of ['natural','half-natural','long-gaps','half-long']){
 const rows=csv(name,name.startsWith('half')?192:194);
 assert.equal(sum(rows,'fullyCovered'),0);console.log(name,sum(rows,'clusters'));
}
const layers=csv('audit/layers',965),singles=csv('audit/frames',579);
for(const g of ['bang56','short56','long56','solo','side']){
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
 assert.equal(a.length,exact?70:316);assert.ok(sum(a,'red56')<sum(a,'red55'));
 console.log(exact,sum(a,'red55'),sum(a,'red56'));
}
const base=csv('../v1-turn-r55/continuity',24);
const updated=csv('continuity',24);
for(const v of updated){
 const before=base.find(x=>x.mesh===v.mesh);
 assert.equal(+before.step55,+v.step55);
 assert.equal(+v.step56,Math.min(+before.step54,+v.step55));
}
for(const rev of [55,56]){
 const a=csv('tracks'+rev,24*193);
 for(const v of updated)assert.ok(a.filter(x=>x.mesh===v.mesh).every((x,i)=>+x.k===i&&Number.isFinite(+x.step)));
}
const config=JSON.parse(fs.readFileSync('viewer/Nagi.model3.json')).FileReferences;
for(const name of [config.Moc,...config.Textures,...Object.values(config.Motions).flat().map(x=>x.File)])assert.ok(fs.statSync('viewer/'+name).size>0);
console.log('OK');
