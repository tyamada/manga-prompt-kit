const fs=require('fs'),assert=require('assert/strict')
const read=f=>{let [h,...a]=fs.readFileSync(f+'.csv','utf8').trim().split(/\r?\n/).map(s=>s.split(','));return a.map(r=>Object.fromEntries(h.map((k,i)=>[k,isNaN(+r[i])?r[i]:+r[i]])))}
let a=read('../v1-turn-r76/lines'),b=read('lines'),c=read('compare')
const avg=v=>+(v.reduce((s,n)=>s+n,0)/v.length).toFixed(3)
for(let [v,r] of [a,b].entries()){
assert.equal(r.length,193)
const m=c.filter(q=>q.version==76+v)
assert.equal(m.length,193)
for(let field of ['livex','livey','livew460','livew474','livemedianDY','livep90DY','liveforeRGB','livesideRGB','livechinRGB']){
let z=r.map((q,k)=>field.match(/DY|RGB/)?q[field]:Math.abs(q[field]-r[Math.max(0,k-1)][field]))
console.log(field,avg(z),Math.max(...z),z.indexOf(Math.max(...z)))}
for(let t of [0,1]){
let w=r.filter(q=>!t||!q.offset)
console.log(w.length,...['w460','w474','x','y'].map(f=>avg(w.map(q=>Math.abs(q['art'+f]-q['live'+f])))),...['forehead','cheek','chin','neck','jawMeanPx'].map(f=>avg(w.map(q=>m[q.k][f]))))}
console.log('k x y width460 width474 medianDY')
for(let k of [35,50,64,69,102,103,136,137,129,130,131,132,140,144,185,189]){let q=r[k];console.log(k,q.livex,q.livey,q.livew460,q.livew474,q.livemedianDY)}
}

require("./Trajectory.cjs")
const local=read('local')
assert.equal(local.length,579)
const regions=read('regions')
assert.equal(regions.length,579)
const cols=['noseDark','mouthDark','browMismatch','foreheadMismatch','cheekDarkMAE','partWidth206']
for(const f of cols){
 let z=regions.filter(r=>r.version===76),w=regions.filter(r=>r.version===77)
 assert(z.length===193&&w.length===193)
 let error=v=>avg(v.map((q,i)=>Math.abs(q[f]-regions[3*i][f])))
 console.log(f,error(z),error(w))
}
const outline=read("outline")
const series=b.map((q,i)=>{
 const pair=f=>[a,b].map(r=>f(r[i],r[Math.max(0,i-1)]))
 return [pair((x,p)=>+Math.hypot(x.livex-p.livex,x.livey-p.livey).toFixed(1)),pair(x=>x.livemedianDY),[a[i].livew460,q.livew460,q.artw460],[a[i].livew474,q.livew474,q.artw474],...['earStep','jawStep'].map(f=>[local[i*3][f],local[i*3+1][f]]),[a[i].livex,q.livex,q.artx],[a[i].livey,q.livey,q.arty],...cols.map(f=>[1,2,0].map(t=>regions[3*i+t][f])),[1,2].map(t=>outline[3*i+t].lowerMAE)]
})
const detail=b.map((r,i)=>[a[i],r].map(q=>'（'+q.livex+'、'+q.livey+'）').concat(['earStep','centralDarkWidth'].flatMap(f=>[local[3*i],local[3*i+1]].map(v=>v[f]<0?'—':+v[f].toFixed(2)))))
if(fs.existsSync('template.html'))fs.writeFileSync('index.html',fs.readFileSync('template.html','utf8').replace('DETAILS',JSON.stringify(detail)).replace('METRICS',JSON.stringify(series)).replace('TIMES',JSON.stringify(b.filter(x=>!x.offset).map(x=>x.k))))
const html=fs.readFileSync('index.html','utf8')
assert(html.includes(JSON.stringify(series)))
new Function(html.split('<script>')[1].split('</script>')[0])
for(let f of ['natural','half-natural']){
 let v=read(f)
 assert.equal(v.length,f==='natural'?194:192)
 console.log(f,...['clusters','fullyCovered'].map(h=>v.reduce((s,r)=>s+r[h],0)))
}
const check=(f,n,t)=>{let r=read(f);assert.equal(r.length,n);assert(r.every(t),f);return r}
check('prior-openings',21,r=>r.brightPixels>0)
check('outline',579,r=>Number.isFinite(r.lowerMAE))
check('focus',579,r=>Number.isFinite(r.shade))
check('sections',193*2*(40+46),r=>Number.isFinite(r.extra))
for(const f of ['natural','half-natural'])assert(read(f).every(r=>r.fullyCovered===0),f)
check('full-height',97,r=>r.y76===r.y77)
if(!process.argv.includes('--art')){
check('guard',663,r=>r.unexpectedBeyondTolerance===0&&r.drawOrderInversions===0)
let v=check('validation',567,r=>!r.rigDifferences&&!r.visibleFlips&&r.idlePixelDiff<=0&&r.maxAlphaDelta<1e-5&&r.maxVertexDeltaPx<.05)
console.log('idle',v.filter(r=>r.idlePixelDiff===0).length,'max vertex',Math.max(...v.map(r=>r.maxVertexDeltaPx)))
check('between',3962,r=>!r.visibleFlips)
for(const f of ['curves.csv','frames.csv','overall.csv','offsets.csv',...fs.readdirSync('viewer').filter(n=>n.endsWith('motion3.json')).map(n=>'viewer/'+n)])assert(fs.readFileSync(f).equals(fs.readFileSync('../v1-turn-r76/'+f)),f)
for(const f of ['turn.mp4','reference.mp4','NagiV1R77.cmo3','viewer/Nagi.moc3'])assert(fs.statSync(f).size>0)
for(const m of fs.readFileSync('README.md','utf8').matchAll(/\]\(([^)]+)\)/g))if(!m[1].startsWith('http'))assert(fs.existsSync(m[1]),m[1])
}
const vm=require('node:vm')
let view={}
const env={document:{querySelector:s=>view[s]??={selectedIndex:0,setAttribute(){}},querySelectorAll:()=>[{}, {}, {}, {}],getElementById:id=>view[id]??={setAttribute(){},append(){}},createElement:()=>({})}}
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0]+';for(let i=0;i<193;i++)show(i);for(let i=0;i<15;i++){field.selectedIndex=i;plot()}',env)
assert(!env.document.querySelector('#graph').innerHTML.includes('NaN'))
const ref=JSON.parse(fs.readFileSync('viewer/Nagi.model3.json')).FileReferences
for(const f of [ref.Moc,...ref.Textures,...Object.values(ref.Motions).flat().map(r=>r.File)])assert(fs.statSync('viewer/'+f).size>0)

console.log('PASS')
const pv=read('pixel-guard')
assert.equal(pv.length,193)
const affected=new Set([1,2,3,4,5,35,131,190,191])
for (const q of pv) assert.equal(q.differentRGBA>0,affected.has(q.k))
const jaw=read('common-jaw')
assert.equal(jaw.length,193)
assert.equal(jaw[35].commonColumns,85)
assert(jaw[35].mean77<jaw[35].mean76)
const tracked=read('tracked')
assert.equal(tracked.length,5)
for(const q of tracked)assert(q.nearestLight===0 && q.nearestGap===(q.k===4?5:0))
for(const name of ['gap-shifts','openings'])assert.equal(read(name).length,0)
assert.equal(read('intervals').length,96)
assert.equal(read('transitions').length,192)
assert.equal(read('trajectory').length,193)
assert.equal(read('full-height').filter(q=>q.y77===46 && !q.alphaMaskDifference).length,97)
console.log('PASS 77')
