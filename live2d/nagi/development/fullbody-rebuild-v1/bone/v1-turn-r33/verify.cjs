const fs=require('fs'),vm=require('vm'),assert=require('assert')
function read(f){let [h,...r]=fs.readFileSync(f+'.csv','utf8').trim().split(/\r?\n/);return r.map(l=>Object.fromEntries(l.split(',').map((v,j)=>[h.split(',')[j],+v])))}
let a=read('validation'),b=read('between'),c=read('preserve'),d=read('../v1-fit/joints')
console.log(a.length,a.filter(i=>i.idlePixelDiff===0).length,b.length,c.length,Math.max(...d.map(i=>i.maxLengthErrorCm)))
assert(a.length===567&&b.length===3962&&c.length===567&&d.length===567);assert(a.every(i=>!i.rigDifferences&&!i.visibleFlips&&i.idlePixelDiff<=0)&&b.every(i=>!i.visibleFlips)&&c.every(i=>!i.maxOpacityChange&&!i.changedOrders&&!i.chinChanges&&!i.longChanges&&i.neckChanges<=(i.total>398&&i.total<494?3:0)&&(!i.changedMeshes||i.total>398&&i.total<494)))
for(let v of JSON.stringify(JSON.parse(fs.readFileSync('viewer/Nagi.model3.json'))).matchAll(/"([^"]+\.(?:json|png|moc3))"/g))assert(fs.existsSync('viewer/'+v[1]))
assert(a.filter(i=>i.idlePixelDiff===0).length===56&&c.every(i=>i.changedMeshes===0))
assert(Math.max(...d.map(i=>i.maxLengthErrorCm))<.000026)
assert(read('pivots').length===40&&read('pivots').every(i=>i.peakDegrees>0&&i.keys>97))
assert(read('meshes').length===416&&read('meshes').every(i=>i.textureDiff===0))
const els={},get=k=>els[k]??={value:0},ctx={document:{getElementById:get}}
vm.runInNewContext(fs.readFileSync('locks.js','utf8')+fs.readFileSync('cheeks.js','utf8')+fs.readFileSync('separation.js','utf8')+fs.readFileSync('forehead.js','utf8')+fs.readFileSync('neck.js','utf8')+fs.readFileSync('motion.js','utf8')+fs.readFileSync('data.js','utf8')+fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0],ctx)
assert(vm.runInNewContext('same.length',ctx)===35)
for(let i=0;i<97;i++){
 for(let j=0;j<17;j++)for(let k of ['edge','x','width','shade','ink','tipX','tipY']){
  get('part').value=j
  get('metric').value=k
  ctx.show(i);assert(!/NaN|undefined/.test(get("foreheadPlot").innerHTML)&&get("foreheadPlot").innerHTML.includes("polyline"))
  assert(!/undefined|NaN/.test(get('holes').textContent))
  assert(!/NaN|undefined/.test(get('lockDiff').textContent))
  assert(get('splitArea').textContent.match(/\d+\.\d+/g).length===6)
  for(let key of ['lockRows','rows','chart','brow','visible','edges','stackTable','jawDelta','cheekDelta','moves','chinRows','rim','earRows','jawRows','jawGraph','cheekGraph'])assert(!/NaN|undefined|Infinity/.test(get(key).innerHTML))
 }
 for(let key of ['lockImage','idle','ref','before','after','outline','facePic','ears'])assert(fs.existsSync(get(key).src))
 get('only').checked=true
 ctx.show(i)
 assert(get('bar').value===get('jump').value)
 get('only').checked=false
}
assert(read('all').length===1649)
console.log('PASS')
const stacks=fs.readFileSync('stack.csv','utf8').trim().split(/\r?\n/).slice(1).map(x=>x.split(','))
let orders=new Map(),changed=[]
for(let [rev,f,id,order] of stacks){
 let k=f+'/'+id
 if(rev==='32')orders.set(k,order)
 else if(orders.get(k)!==order){
  assert(id==='Under_Profile'&&order==='538'&&orders.get(k)==='537')
  changed.push(+f)
 }
}
assert.deepStrictEqual(changed,[])
for(let name of ['ears','face','skin','outline','gaps','brows','brow-gap']){
 let rows=read(name)
 assert(new Set(rows.map(x=>x.frame)).size===97)
 if(name==='skin')for(let side of ['left','right']){
  let raw=fs.readFileSync('skin.csv','utf8').trim().split(/\r?\n/).slice(1)
  let sample=rows.filter((r,i)=>!r.offset&&raw[i].split(',')[4]===side)
  assert(sample.length===35)
  console.log(side,...['r32SkinPercent','r33SkinPercent'].map(key=>(sample.reduce((s,r)=>s+Math.abs(r[key]-r.artSkinPercent),0)/35).toFixed(3)))
 }
}
console.log('PASS order and frames')
assert(read('intervals').length===34*14&&read('steps').length===96*14&&read('ear-rim').length===97*6)
assert(vm.runInNewContext("movement.length===97 && movement.slice(1).every(x=>x.length===14)",ctx))
assert(read('chin-edge').length===291)
assert(c.every(r=>r.chinTipDeltaPx===0&&r.lowestDeltaPx===0))
assert(vm.runInNewContext("chinStats.length===97 && chinStats.every(q=>q.length===3&&q.flat().every(Number.isFinite))",ctx))
for(const file of ['jaw-board.png','focus.png','comparison.mp4','turn-v3.mp4'])assert(fs.statSync(file).size>0)
console.log("PASS chin and media")
const neck=read('neck')
assert(neck.length===291)
for(let i=0;i<97;i++){
 let [art,old,now]=neck.slice(i*3,i*3+3)
 assert(art.frame===i&&old.version===32&&now.version===33&&old.frame===i&&now.frame===i)
 assert(fs.existsSync('neck/'+i+'.png')&&now.width>0&&now.width<60)
}
for(let version of [32,33]){
 let lines=neck.filter(r=>r.version===version&&r.centerSpan>10)
 console.log('neck',version,lines.map(r=>[r.frame,r.centerSpan,r.spanY]))
}
const locks=read('locks')
assert(locks.length===388&&read('contact').length===194)
for(let i=0;i<97;i++){
 let pair=locks.filter(x=>x.frame===i)
 assert(pair.length===4&&pair.every(x=>Number.isFinite(x.maskDiff)&&x.sharedPixels>0))
}
assert(read('separation').filter((x,i,all)=>x.version===33&&x.area!==all[i-2].area).length===0)
console.log('PASS locks and separation')
