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
for(const x of csv('full-height',97))assert.ok(+x.y59===46&&+x.alphaMaskDifference===0);
const guard=csv('guard',663);
for(const k of ['unexpectedBeyondTolerance','maxOtherVertexPx','maxOpacityDelta','drawOrderInversions'])assert.equal(sum(guard,k),0);
assert.equal(sum(csv('between',3962),'visibleFlips'),0);
for(const name of ['natural','half-natural','long-gaps','half-long']){
 const rows=csv(name,name.startsWith('half')?192:194);
 assert.equal(sum(rows,'fullyCovered'),0);console.log(name,sum(rows,'clusters'));
}
const layers=csv('audit/layers',965),singles=csv('audit/frames',579);
for(const g of ['bang59','short59','long59','solo','side']){
 const a=layers.filter(x=>x.group===g);
 assert.equal(a.length,193);assert.ok(a.every((v,i)=>+v.k===i));
 assert.equal(sum(a,'smallAtBoth'),0);assert.equal(sum(a,'skin16'),0);
 if(g.endsWith('59')){
 const b=singles.filter(x=>x.group===g);
 assert.equal(b.length,193);assert.ok(b.every((v,i)=>+v.k===i&&+v.area>0));
 assert.equal(sum(b,'smallGroups'),sum(a,'linkToLarger'));
 }
}
csv('audit/remaining',0);
const seam=csv('seam',386);
for(const exact of [true,false]){
 const a=seam.filter(v=>(+v.offset===0)===exact);
 assert.equal(a.length,exact?70:316);
 console.log('Skin',exact,sum(a,'red58'),sum(a,'red59'),sum(a,'hiddenSkin'));
}
const profiles=csv('profiles',832);
for(const id of ['Hair_ShortEar_L','Hair_ShortSide_L']){
 const a=profiles.filter(v=>v.mesh===id),b=profiles.filter(v=>v.mesh==='Tip_'+id);
 assert.deepEqual(a,b.map(v=>({...v,mesh:id})));
 assert.ok(a.every(v=>+v.right>+v.left));
}
const u=csv('audit/tufts',772);
for(const rev of [58,59]){
 const t=csv('tracks'+rev,193*24);
 for(const side of ['ear','cheek']){
 const r=u.filter(x=>+x.rev===rev&&x.strand===side);
 assert.equal(r.length,193);assert.ok(r.every((x,i)=>+x.k===i));
 console.log('active',side,rev,r.filter(x=>+x.rows).length);
 }}
for(const f of fs.readdirSync('viewer').filter(n=>n.endsWith('.json'))){
 assert.ok(fs.readFileSync('viewer/'+f).equals(fs.readFileSync('../v1-turn-r58/viewer/'+f)));
}
for(const f of ['curves.csv','offsets.csv'])assert.ok(fs.readFileSync(f).equals(fs.readFileSync('../v1-turn-r58/'+f)));
const cfg=JSON.parse(fs.readFileSync('viewer/Nagi.model3.json')).FileReferences;
for(const n of [cfg.Moc,...cfg.Textures])assert.ok(fs.statSync('viewer/'+n).size>0)
console.log('OK');
