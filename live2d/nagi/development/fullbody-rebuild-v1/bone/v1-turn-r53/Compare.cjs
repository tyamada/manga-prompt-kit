const fs=require("fs")
function read(n){let [h,...r]=fs.readFileSync(n+'.csv','utf8').trim().split(/\r?\n/);let names=h.split(',');return r.map(l=>Object.fromEntries(l.split(',').map((v,i)=>[names[i],v===''?null:isNaN(+v)?v:+v])))}
let p='../v1-turn-r52-audit/',output=['lock,metric,r52,r53,delta']
for(let [file,key,fields] of [['height','lock',['range','relativeRange','stepMax','halfStepMax']],['ranges','lock',['rangePct','minArc','maxArc','maxFullStep']],['border-summary','region',['roughness','kinkPercent','distance','matchedPercent']]]){
 let old=read(p+file),now=read('audit/'+file)
 now.forEach((r,i)=>{
 if(r[key]!==old[i][key])throw Error('order')
 if(r.source!==undefined&&(r.source!==1||r.sample!=='exact'))return
 for(let f of fields)output.push([r[key],f,old[i][f],r[f],+(r[f]-old[i][f]).toFixed(4)].join(','))
 })
}
let prior=read(p+'central'),rows=read('audit/central')
let exact=rows.filter(r=>!r.offset&&r.liveY&&r.artY)
for(let arr of [exact.map(r=>prior[r.half]),exact]){
 console.log(arr.length,arr.reduce((v,r)=>v+Math.abs(r.artY-r.liveY),0)/arr.length)
}
fs.writeFileSync('audit/compared.csv',output.join('\n')+'\n')
fs.writeFileSync('audit/center-pairs.csv','half,seconds,artY,y52,y53,artWidth,width52,width53\n'+exact.map(r=>[r.half,(r.half/60).toFixed(3),r.artY,prior[r.half].liveY,r.liveY,r.artEndWidth,prior[r.half].liveEndWidth,r.liveEndWidth].join(',')).join('\n')+'\n')
let arcs=read('audit/track'),lengths=read('audit/length'),refs=read('overall')
let spans=['lock,half,seconds,ref,offset,arc,tipY,artSpan,modelSpan,artBottom,modelBottom,shapeDifference']
const lookup=new Map(arcs.map(r=>[r.lock+'_'+r.half,r]))
for(let r of lengths){
 let t=lookup.get(r.lock+'_'+r.half), ref=refs[r.half]
 spans.push([r.lock,r.half,r.seconds,ref.ref,ref.offset,t?.arc,t?.y,r.artHeight||'',r.hairHeight||'',r.bottomArt>=0?r.bottomArt:'',r.bottomLive>=0?r.bottomLive:'',r.shapeXor].join(','))
}
if(spans.length!==4247||arcs.length!==3438)throw Error('incomplete')
fs.writeFileSync('audit/silhouette.csv',spans.join('\n')+'\n')
const oldTrack=read(p+'track'),artComparison=['group,sample,n,shape52,shape53,widthPairs,widthError52,widthError53']
const oldLocks=read('../v1-turn-r52/locks'),locks=read('locks')
for(let [group,regex] of [['bangs',/^Bang/],['side',/^(Short|Temple)/],['correction',/^(FineR|OuterL|InnerL|Center)$/]]){
 for(let sample of ['exact','mid','all']){
 let n=0,w=0,a=0,b=0,x=0,y=0
 for(let i=0;i<locks.length;i++){
 let u=oldLocks[i],v=locks[i]
 if(!regex.test(v.lock.slice(9))||sample==='exact'&&v.offset!==0||sample==='mid'&&v.half%2===0)continue
 if(u.shapeDiff>=0&&v.shapeDiff>=0){n++;a+=u.shapeDiff;b+=v.shapeDiff}
 if(u.pairs&&v.pairs){w++;x+=Math.abs(u.width-u.artWidth);y+=Math.abs(v.width-v.artWidth)}
 }
 artComparison.push([group,sample,n,(a/n).toFixed(5),(b/n).toFixed(5),w,(x/w).toFixed(4),(y/w).toFixed(4)].join(','))
 }}
fs.writeFileSync('audit/shape-summary.csv',artComparison.join('\n')+'\n')
let adjacent=['side,fromHalf,toHalf,deltaSide52,deltaTemple52,relativeChange52,deltaSide53,deltaTemple53,relativeChange53']
for(let side of ['R','L'])for(let k=1;k<=189;k++){
 const changes=(s,id)=>{let g=s.filter(r=>r.lock===id+'_'+side);return g[k+1].y-g[k-1].y}
 const values=[oldTrack,arcs].flatMap(s=>{let a=changes(s,'ShortSide'),b=changes(s,'Temple');return [a,b,Math.abs(a-b)].map(x=>x.toFixed(4))})
 adjacent.push([side,k,k+2,...values].join(','))
}
fs.writeFileSync('audit/adjacent.csv',adjacent.join('\n')+'\n')
