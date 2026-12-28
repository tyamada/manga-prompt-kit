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
 console.log(g,a.filter(r=>+r.offsetSec===0).length,stats(a,'xor63','xor64','edgeMiss63','edgeMiss64'))
 if(g==='full'){console.log(stats(a,'skinCovered63','skinCovered64','hairToSkin63','hairToSkin64'));continue}
 assert(b.length===193&&b.every((r,i)=>+r.k===i))
 console.log(stats(b,'area63','area64','step63','step64',...(g==='back'?['center64']:[])))
}
for(const pair of new Set(overlap.map(r=>r.first+'-'+r.second))){
 const a=overlap.filter(r=>r.first+'-'+r.second===pair)
 assert(a.length===193&&a.every((r,i)=>+r.k===i))
 console.log(pair,stats(a,'overlap63','overlap64'))
}
assert(read('full-height',97).every(r=>r.y63===r.y64))
for(const f of ['natural','half-natural','long-gaps','half-long']){
 const rows=read(f,f.startsWith('half')?192:194)
 console.log(f,'color candidates',rows.reduce((s,r)=>s+Number(r.fullyCovered),0))
}
if(process.argv.includes('--art')) process.exit()
for(const [f,n,keys] of [['guard',663,['unexpectedBeyondTolerance','maxOtherVertexPx','drawOrderInversions']],['validation',567,['rigDifferences','maxVertexDeltaPx','visibleFlips','idlePixelDiff']],['between',3962,['visibleFlips','maxDeviation']],['audit/groups',772,['alphaArea']]]){
 const a=read(f,n)
 console.log(f,stats(a,...keys))
 for(const key of keys)if(key==='maxOtherVertexPx')assert(a.every(r=>+r[key]<=.002),key);else if(!['maxDeviation','alphaArea','maxVertexDeltaPx','idlePixelDiff'].includes(key))assert(a.every(r=>+r[key]===0),key)
 if(f==='validation'){
 const idle=a.filter(r=>+r.idlePixelDiff>=0)
 assert(idle.length>0&&idle.every(r=>+r.idlePixelDiff===0))
 console.log('idle',idle.length)
 }
}

for(const f of fs.readdirSync('viewer').filter(x=>x.endsWith('.motion3.json')))assert(fs.readFileSync('viewer/'+f).equals(fs.readFileSync('../v1-turn-r63/viewer/'+f)))

const cover=read('audit/cover',772)
for(const side of ['0','1'])console.log('temple',side,stats(cover.filter(r=>r.side===side&&r.group==='short'),'shared128'))
assert(outline.filter(r=>r.group==='back').every(r=>+r.center64===36000))
for(const motion of ['all','wave','explain','bow','shift','turn','mouth'])assert(fs.readdirSync('viewer').some(x=>x.startsWith(motion)&&x.endsWith('.motion3.json')))
const manifest=JSON.parse(fs.readFileSync('viewer/Nagi.model3.json','utf8')).FileReferences
for(const path of [manifest.Moc,...manifest.Textures,...Object.values(manifest.Motions).flat().map(m=>m.File)])assert(fs.statSync('viewer/'+path).size>0)
for(const name of ['back','bangs','short','long','reference'])assert(fs.statSync('hair/'+name+'.mp4').size>0)
const alpha=read('audit/alpha',386),inspect=read('audit/inspect',120),cand=read('audit/candidates',3)
assert(alpha.every(r=>+r.atLeast3px===0))
assert(alpha.filter(r=>r.group==='back').every(r=>+r.noNearbyClear===0))
const seam=inspect.filter(r=>r.source==='Spaces')
assert.equal(seam.length,alpha.reduce((s,r)=>s+Number(r.noNearbyClear),0))
assert(seam.every(r=>+r.alphaArt===255&&+r.alpha64===255&&parseInt(r.artRGB.slice(0,2),16)<=118))
assert(cand.every(r=>+r.minAlphaWithin2<32))
const full=art.filter(r=>r.group==='full')
assert(+full[131].xor64<+full[131].xor63)
const pair=overlap.find(r=>r.first==='long'&&r.second==='back'&&+r.k===144)
assert(+pair.overlap64<+pair.overlap63)
const tip=outline.find(r=>r.group==='long'&&+r.k===191)
assert(+tip.step64<+tip.step63)
const before=read('../v1-turn-r63/audit/views',32)
for(const r of read('audit/views',32).filter(r=>r.group==='back'&&r.projection==='volume'&&['left45','left135'].includes(r.view))){
 const p=before.find(v=>v.group===r.group&&v.projection===r.projection&&v.view===r.view)
 assert(+r.iou>+p.iou&&+r.edgeMissPct<+p.edgeMissPct)
}
assert(read('guard',663).every(r=>+r.maxOpacityDelta===0))
assert(outline.filter(r=>['bang','short'].includes(r.group)).every(r=>+r.shapeXor===0))
for(const file of ['frames.csv','overall.csv','curves.csv','offsets.csv'])assert(fs.readFileSync(file).equals(fs.readFileSync('../v1-turn-r63/'+file)))
for(const m of fs.readFileSync('README.md','utf8').matchAll(/\]\(([^)]+)\)/g))if(!m[1].startsWith('http'))assert(fs.existsSync(m[1]),m[1])
for(const f of ['hair/index.html','views.html'])new Function(fs.readFileSync(f,'utf8').split('<script>')[1].split('</script>')[0])
for(const r of read('audit/views',32))assert(fs.statSync('views/'+r.view+'.png').size>100)
const order=read('audit/order',193*31)
for(const r of order.filter(x=>+x.opacity>0.01)){
 if(/^(Tip_)?Hair_LongRoot/.test(r.mesh))assert(r.behindEar==='true'&&(r.behindNeck==='true'||([1,191].includes(+r.k)&&+r.neckBoundsPx===0)))
 if(/^(Tip_)?Hair_Long(Side|Fork)/.test(r.mesh))assert(r.aboveShoulder==='true')
 if(/Back/.test(r.mesh))assert(r.belowShoulder==='true')
}
const outer=read('audit/outer',386)
const total=key=>outer.reduce((sum,x)=>sum+(+x[key]),0)
console.log('outer error',total('sumError63')/total('matchedRows'),total('sumError64')/total('matchedRows'))
assert(read('audit/fall',2702).every(r=>+r.x64>=0))
