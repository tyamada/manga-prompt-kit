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
 console.log(g,a.filter(r=>+r.offsetSec===0).length,stats(a,'xor59','xor60','edgeMiss59','edgeMiss60'))
 if(g==='full'){console.log(stats(a,'skinCovered59','skinCovered60','hairToSkin59','hairToSkin60'));continue}
 assert(b.length===193&&b.every((r,i)=>+r.k===i))
 console.log(stats(b,'area59','area60','step59','step60',...(g==='back'?['center60']:[])))
}
for(const pair of new Set(overlap.map(r=>r.first+'-'+r.second))){
 const a=overlap.filter(r=>r.first+'-'+r.second===pair)
 assert(a.length===193&&a.every((r,i)=>+r.k===i))
 console.log(pair,stats(a,'overlap59','overlap60'))
}
assert(read('full-height',97).every(r=>r.y59===r.y60))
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

for(const f of fs.readdirSync('viewer').filter(x=>x.endsWith('.motion3.json')))assert(fs.readFileSync('viewer/'+f).equals(fs.readFileSync('../v1-turn-r59/viewer/'+f)))
