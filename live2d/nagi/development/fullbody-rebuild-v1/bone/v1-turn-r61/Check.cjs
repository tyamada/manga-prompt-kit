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
 console.log(g,a.filter(r=>+r.offsetSec===0).length,stats(a,'xor60','xor61','edgeMiss60','edgeMiss61'))
 if(g==='full'){console.log(stats(a,'skinCovered60','skinCovered61','hairToSkin60','hairToSkin61'));continue}
 assert(b.length===193&&b.every((r,i)=>+r.k===i))
 console.log(stats(b,'area60','area61','step60','step61',...(g==='back'?['center61']:[])))
}
for(const pair of new Set(overlap.map(r=>r.first+'-'+r.second))){
 const a=overlap.filter(r=>r.first+'-'+r.second===pair)
 assert(a.length===193&&a.every((r,i)=>+r.k===i))
 console.log(pair,stats(a,'overlap60','overlap61'))
}
assert(read('full-height',97).every(r=>r.y60===r.y61))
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

for(const f of fs.readdirSync('viewer').filter(x=>x.endsWith('.motion3.json')))assert(fs.readFileSync('viewer/'+f).equals(fs.readFileSync('../v1-turn-r60/viewer/'+f)))

const join=read('audit/seams',772), islands=read('audit/connectivity',193)
for(const zone of new Set(join.map(x=>x.zone))){
 const a=join.filter(r=>r.zone===zone)
 assert(a.every((r,i)=>i===+r.k))
 console.log(zone,stats(a,'rough60','rough61','valley60','valley61'))
}
console.log('1.033–1.133',stats(islands.slice(62,69),'outsideTwo60','outsideTwo61','tiny60','tiny61'))
const total=art.filter(r=>r.group==='full')
console.log('same-time',stats(total.filter(r=>!+r.offsetSec),'hairToSkin60','hairToSkin61','skinCovered60','skinCovered61'))
console.log('rear',stats(outline.filter(r=>r.group==='back'&&+r.k>=101&&+r.k<=118),'step60','step61'))
console.log('rear k108',stats(outline.filter(r=>r.group==='back'&&+r.k===108),'step60','step61'))
for(const k of [64,67])console.log(k,stats(total.slice(k,k+1),'hairToSkin60','hairToSkin61','skinCovered60','skinCovered61'))
const cover=read('audit/cover',772)
for(const side of ['0','1'])console.log('temple',side,stats(cover.filter(r=>r.side===side&&r.group==='short'),'shared128'))
assert(outline.filter(r=>r.group==='back').every(r=>+r.center61===36000))
for(const motion of ['all','wave','explain','bow','shift','turn','mouth'])assert(fs.readdirSync('viewer').some(x=>x.startsWith(motion)&&x.endsWith('.motion3.json')))
const manifest=JSON.parse(fs.readFileSync('viewer/Nagi.model3.json','utf8')).FileReferences
for(const path of [manifest.Moc,...manifest.Textures,...Object.values(manifest.Motions).flat().map(m=>m.File)])assert(fs.statSync('viewer/'+path).size>0)
for(const name of ['back','bangs','short','long','reference'])assert(fs.statSync('hair/'+name+'.mp4').size>0)
