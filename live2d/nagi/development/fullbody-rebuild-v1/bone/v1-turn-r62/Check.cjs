const fs=require('node:fs'),assert=require('node:assert/strict')
process.chdir(__dirname)
function read(file,n){
 const [h,...rows]=fs.readFileSync(file+'.csv','utf8').trim().split(/\r?\n/).map(r=>r.split(','))
 assert.equal(rows.length,n,file)
 return rows.map(r=>Object.fromEntries(h.map((k,i)=>[k,r[i]])))
}
function stats(a,...keys){
 assert(a.length)
 return keys.map(key=>{
 const v=a.map(r=>+r[key]),m=Math.max(...v)
 return key+' '+[Math.min(...v),+(v.reduce((s,x)=>s+x)/v.length).toFixed(2),m].join('/')+'@'+(a[v.indexOf(m)].k??v.indexOf(m))
 }).join(' ')
}
const art=read('audit/art',965),outline=read('audit/outline',772),overlap=read('audit/overlap',1158)
for(const g of ['bang','short','long','back','full']){
 const a=art.filter(r=>r.group===(g==='bang'?'bangs':g)),b=outline.filter(r=>r.group===g)
 assert(a.length===193&&a.every((r,i)=>+r.k===i))
 console.log(g,a.filter(r=>+r.offsetSec===0).length,stats(a,'xor61','xor62','edgeMiss61','edgeMiss62'))
 if(g==='full'){console.log(stats(a,'skinCovered61','skinCovered62','hairToSkin61','hairToSkin62'));continue}
 assert(b.length===193&&b.every((r,i)=>+r.k===i))
 console.log(stats(b,'area61','area62','step61','step62',...(g==='back'?['center62']:[])))
}
for(const pair of new Set(overlap.map(r=>r.first+'-'+r.second))){
 const a=overlap.filter(r=>r.first+'-'+r.second===pair)
 assert(a.length===193&&a.every((r,i)=>+r.k===i))
 console.log(pair,stats(a,'overlap61','overlap62'))
}
assert(read('full-height',97).every(r=>r.y61===r.y62))
for(const f of ['natural','half-natural','long-gaps','half-long']){
 const rows=read(f,f.startsWith('half')?192:194)
 assert(rows.every(r=>+r.fullyCovered===0))
}
if(process.argv.includes('--art')) process.exit()
for(const [f,n,keys] of [['guard',663,['unexpectedBeyondTolerance','maxOtherVertexPx','drawOrderInversions']],['validation',567,['rigDifferences','maxVertexDeltaPx','visibleFlips','idlePixelDiff']],['between',3962,['visibleFlips','maxDeviation']],['audit/groups',772,['alphaArea']]]){
 const a=read(f,n)
 console.log(f,stats(a,...keys))
 for(const key of keys)if(!['maxDeviation','alphaArea','maxVertexDeltaPx','idlePixelDiff'].includes(key))assert(a.every(r=>+r[key]===0),key)
 if(f==='validation'){
 const idle=a.filter(r=>+r.idlePixelDiff>=0)
 assert(idle.length>0&&idle.every(r=>+r.idlePixelDiff===0))
 console.log('idle',idle.length)
 }
}

for(const f of fs.readdirSync('viewer').filter(x=>x.endsWith('.motion3.json')))assert(fs.readFileSync('viewer/'+f).equals(fs.readFileSync('../v1-turn-r61/viewer/'+f)))

const cover=read('audit/cover',772)
for(const side of ['0','1'])console.log('temple',side,stats(cover.filter(r=>r.side===side&&r.group==='short'),'shared128'))
assert(outline.filter(r=>r.group==='back').every(r=>+r.center62===36000))
for(const motion of ['all','wave','explain','bow','shift','turn','mouth'])assert(fs.readdirSync('viewer').some(x=>x.startsWith(motion)&&x.endsWith('.motion3.json')))
const manifest=JSON.parse(fs.readFileSync('viewer/Nagi.model3.json','utf8')).FileReferences
for(const path of [manifest.Moc,...manifest.Textures,...Object.values(manifest.Motions).flat().map(m=>m.File)])assert(fs.statSync('viewer/'+path).size>0)
for(const name of ['back','bangs','short','long','reference'])assert(fs.statSync('hair/'+name+'.mp4').size>0)
const junction=read('audit/junction',772)
assert(junction.every(r=>+r.connectedToOldBody>0&&+r.lost128===0))
const visible=read('audit/visible',193)
assert(visible.every(r=>+r.maxChannelDelta<=1))
assert(read('audit/views',544).filter(r=>+r.row===0&&+r.inside===1).length===32)
assert(read('audit/occlusion',15).every(r=>+r.bareAlpha>=128))
const trace=read('audit/projection',772)
console.log('control',stats(trace,'maxControlError','rootError','joinError'))
const html=fs.readFileSync('hair/index.html','utf8')
new Function(html.split('<script>')[1].split('</script>')[0])
assert(html.includes('function pairAt'))
assert(trace.every(r=>+r.maxControlError<0.001))
assert(read('guard',663).every(r=>+r.maxOpacityDelta===0))
assert(outline.filter(r=>['bang','back'].includes(r.group)).every(r=>+r.shapeXor===0))
for(const file of ['frames.csv','overall.csv','curves.csv','offsets.csv'])assert(fs.readFileSync(file).equals(fs.readFileSync('../v1-turn-r61/'+file)))
for(const m of fs.readFileSync('README.md','utf8').matchAll(/\]\(([^)]+)\)/g))if(!m[1].startsWith('http'))assert(fs.existsSync(m[1]),m[1])
