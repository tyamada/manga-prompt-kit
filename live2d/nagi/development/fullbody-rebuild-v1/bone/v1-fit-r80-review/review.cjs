const fs=require('fs'),assert=require('assert'),path=require('path')
const read=(file,head=true)=>fs.readFileSync(file+'.csv','utf8').trim().split(/\r?\n/).slice(+head).map(l=>l.split(','))
const tmp=name=>read(path.join(process.argv[2],name),false)
const out=(name,h,r)=>fs.writeFileSync(name+'.csv',h+'\n'+r.map(row=>row.map(x=>typeof x==='number'?+x.toFixed(4):x).join(',')).join('\n')+'\n')
const tree=read('tree'),defs=new Map(tree.filter(x=>x[0]==='deformer').map(x=>[x[1],x])),meshes=tree.filter(x=>x[0]==='mesh'),piv=read('../../rigs/v1/pivots').map(x=>x[0])
const frames=read('../v1-fit-r78/reference-ids'),motion=[...new Set(frames.map(x=>x[2]))].filter(x=>x!=='idle')
const visible=frames.map(()=>new Set()),poses=frames.map(()=>({}))
for(const [t,id] of tmp('visible'))visible[t].add(id)
for(const [t,id,...v] of tmp('pose'))poses[t][id]=v.map(Number)
assert(poses.every(x=>Object.keys(x).length===110))
const child=new Map([...defs.keys()].map(k=>[k,[]]))
for(const [,id,parent] of meshes){
 let v=parent,seen=new Set()
 while(v!=='null'){assert(!seen.has(v)&&defs.has(v),v);seen.add(v);child.get(v).push(id);v=defs.get(v)[2]}
}
const links=[],counts=[],arm=[],summary=[]
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length
for(const n of motion){
 const ts=frames.filter(r=>r[2]===n).map(r=>+r[0])
 const curves=JSON.parse(fs.readFileSync('../v1-fit-r80/viewer/'+n+'.motion3.json')).Curves
 const driver=curves.find(c=>c.Id==='ParamBoneFrame');assert(driver&&driver.Segments[1]===ts[0]&&driver.Segments.at(-1)===ts.at(-1))
 const status={}
 for(const j of piv){
  const children=child.get(j),used=children.filter(id=>ts.some(t=>visible[t].has(id)))
  const v=ts.map(t=>poses[t][j]),span=f=>Math.max(...v.map(f))-Math.min(...v.map(f))
  const loc=Math.max(span(x=>x[0]),span(x=>x[1]))/4,angle=span(x=>x[2]),scale=span(x=>x[3]),world=Math.max(span(x=>x[4]),span(x=>x[5]))/4
  const local=loc>.01||angle>.01||scale>.0001
  const moved=world>.01||Math.max(span(x=>x[6]-x[4]),span(x=>x[7]-x[5]))>.04
  const state=!children.length?'empty':!used.length?'hidden':local?'local':moved?'inherited':'still'
  ;(status[state]??=[]).push(j)
  links.push([n,j,defs.get(j)[2],defs.get(j)[3],ts.length,children.length,used.length,loc,angle,scale,world,+local,+moved,state,used.slice(0,4).join('|')])
 }
 console.log(n,Object.entries(status).map(([k,v])=>k+' '+v.length+(k==='hidden'?' '+v.join(' '):'')).join(' / '))
 counts.push([n,ts.length,curves.length,...['local','inherited','still','hidden','empty'].map(k=>status[k]?.length||0)])
}
console.log('empty',piv.filter(j=>!child.get(j).length),'noFrame',piv.filter(j=>!defs.get(j)[3].includes('ParamBoneFrame')))
out('links','motion,joint,parent,driver,frames,descendants,shown,localAxisPx,angleSpan,scaleSpan,worldAxisPx,localChanged,worldChanged,state,examples',links)
out('counts','motion,frames,curves,local,inherited,still,hidden,empty',counts)
const tracks=new Map(tmp('pixeltracks').slice(1).map(r=>[r[0]+'/'+r[1],r]))
for(const [t,n,f,id,j,layer,opacity,bx,by,ox,oy,ax,ay,method,err] of read('../v1-fit-r78/anchors-r1')){
 if(ax===''||j==='crown'||+opacity<.01)continue
 const a=tracks.get(t+'/'+layer);if(!a||+a[2]<.01)continue
 const q=/Tip\.|wrist\.|^chin$/.test(j)?9:3,x=+a[q],y=+a[q+1]
 arm.push([n,+f,+t,id,j,layer,method,+ax,+ay,+bx,+by,x,y,+err,Math.hypot(ox-ax,oy-ay),Math.hypot(x-ax,y-ay)])
}
out('markers','motion,frame,total,art,joint,mesh,source,artX,artY,boneX,boneY,meshX,meshY,boneError,r1Error,r80Error',arm)
for(const n of motion)for(const j of new Set(arm.map(r=>r[4]))){
 const a=arm.filter(r=>r[0]===n&&r[4]===j);if(!a.length)continue
 const k=a.reduce((x,y)=>x[15]>y[15]?x:y)
 summary.push([n,j,a.length,...[13,14,15].map(i=>mean(a.map(x=>x[i]))),k[15],k[1]/30])
}
out('summary','motion,joint,n,boneMean,r1Mean,r80Mean,worst,seconds',summary)
const projects=[]
for(const n of motion){
 const p=n==='wave-v5'?require('../v1-fit/wave-positions.json'):require('../../skeleton/'+n+'/motion.json').positions
 const subset=frames.filter(r=>r[2]===n)
 for(const [key,track] of Object.entries(p)){
  const id='J'+key.replace('.','');assert(piv.includes(id),id)
  let peak=0,when=0
  for(const [t,,,f] of subset){
   const [x,y]=track[f],v=poses[t][id],delta=Math.hypot((v[4]-1024)*930/3718+x*930/169,(3900-v[5])*930/3718-y*930/169)
   if(delta>peak){peak=delta;when=+f}
  }
  const span=j=>Math.max(...track.map(q=>q[j]))-Math.min(...track.map(q=>q[j]))
  projects.push([n,id,span(0),span(1),span(2),peak,when/30])
 }
 const worst=projects.filter(v=>v[0]===n).sort((a,b)=>b[5]-a[5])[0]
 console.log('peak',n,worst[1],worst[5])
}
assert.equal(projects.length,660)
out('projection','motion,joint,xRangeCm,yRangeCm,zRangeCm,maxXYErrorPx,seconds',projects)
