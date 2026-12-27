const fs=require('fs'),vm=require('vm'),assert=require('assert')
function read(f){let [h,...r]=fs.readFileSync(f+'.csv','utf8').trim().split(/\r?\n/);return r.map(l=>Object.fromEntries(l.split(',').map((v,j)=>[h.split(',')[j],+v])))}
let a=read('validation'),b=read('between'),c=read('preserve'),d=read('../v1-fit/joints')
console.log(a.length,a.filter(i=>i.idlePixelDiff===0).length,b.length,c.length,Math.max(...d.map(i=>i.maxLengthErrorCm)))
assert(a.length===567&&b.length===3962&&c.length===567&&d.length===567);assert(a.every(i=>!i.rigDifferences&&!i.visibleFlips&&i.idlePixelDiff<=0)&&b.every(i=>!i.visibleFlips)&&c.every(i=>!i.maxOpacityChange&&!i.changedOrders&&!i.chinChanges&&!i.longChanges&&!i.neckChanges&&(!i.changedMeshes||i.total>398&&i.total<494)))
for(let v of JSON.stringify(JSON.parse(fs.readFileSync('viewer/Nagi.model3.json'))).matchAll(/"([^"]+\.(?:json|png|moc3))"/g))assert(fs.existsSync('viewer/'+v[1]))
assert(a.filter(i=>i.idlePixelDiff===0).length===56&&c.every(i=>i.changedMeshes===0))
assert(Math.max(...d.map(i=>i.maxLengthErrorCm))<.000026)
assert(read('pivots').length===40&&read('pivots').every(i=>i.peakDegrees>0&&i.keys>97))
assert(read('meshes').length===416&&read('meshes').every(i=>i.textureDiff===0))
const els={},get=k=>els[k]??={value:0},ctx={document:{getElementById:get}}
vm.runInNewContext(fs.readFileSync('data.js','utf8')+fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0],ctx)
assert(vm.runInNewContext('same.length',ctx)===35)
for(let i=0;i<97;i++){
 for(let j=0;j<17;j++)for(let k of ['edge','x','width','shade','ink','tipX','tipY']){
  get('part').value=j
  get('metric').value=k
  ctx.show(i)
  assert(!/undefined|NaN/.test(get('holes').textContent))
  for(let key of ['rows','chart','brow','visible','edges','stackTable','jawRows'])assert(!/NaN|undefined|Infinity/.test(get(key).innerHTML))
 }
 for(let key of ['idle','ref','before','after','outline','facePic'])assert(fs.existsSync(get(key).src))
 get('only').checked=true
 ctx.show(i)
 assert(get('bar').value===get('jump').value)
 get('only').checked=false
}
assert(read('all').length===1649)
console.log('PASS')
