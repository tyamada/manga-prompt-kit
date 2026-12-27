const fs=require('fs'),assert=require('assert')
function read(file){const [h,...rows]=fs.readFileSync(file+'.csv','utf8').trim().split(/\r?\n/);return rows.map(line=>Object.fromEntries(line.split(',').map((v,i)=>[h.split(',')[i],v===''||isNaN(v)?v:+v])))}
const art=read('../../v1-turn-r9/eye-art/measure'),frames=read('../frames'),samples=read('measured')
for(let m of art){m.outerProjected=m.upperOuter;m.midProjected=m.upperMiddle;m.innerProjected=m.upperInner;m.lowerProjected=m.lowerInk}
const keys='pupilX pupilY upperY lowerY lineGap upperStart upperEnd upperSpan lowerStart lowerEnd lowerSpan upperOuter upperMiddle upperInner lowerInk lowerOuterInk lowerInnerInk outerProjected midProjected innerProjected lowerProjected'.split(' ')
const fmt=v=>+v.toFixed(3),diff=(x,y)=>x===''||y===''?'':fmt(x-y)
const sides=['left','right']
let all=[],table=[]
for(const [i,r] of frames.entries()){
 const item={i,time:r.seconds,id:r.id,offset:r.offset,eyes:[]}
 assert(r.total===i+398&&fs.existsSync('frames/'+i+'.png')&&fs.existsSync('../../v1-turn-r9/eye-art/'+r.id+'.png'))
 for(const [j,side] of sides.entries()){
  const a=art.find(m=>m.side===side&&m.id===r.id),[old,now]=[12,13].map(v=>samples.find(m=>m.rev===v&&m.frame===i&&m.side===side))
  assert(a.frame===i+r.offset||i+r.offset===96&&a.id==='N0278')
  assert(Math.abs(now.pupilY-samples.find(m=>m.side===side&&m.frame===0&&m.rev===13).pupilY)<.001)
  const obj={frame:i,time:r.seconds,art:r.id,offset:r.offset,screen:side}
  for(let k of keys){
   obj[k+'Art']=a[k];obj[k+'12']=old[k];obj[k+'13']=now[k]
   obj[k+'Error12']=diff(old[k],a[k]);obj[k+'Error13']=diff(now[k],a[k])
   for(let [rev,m] of [[12,old],[13,now]]){obj[k+'Idle'+rev]=diff(m[k],i?table[j][k+rev]:m[k]);obj[k+'Step'+rev]=i?diff(m[k],table[table.length-2][k+rev]):''}
   obj[k+'ArtStep']=i?diff(a[k],table[table.length-2][k+'Art']):''
  }
  table.push(obj);item.eyes.push({a,old,now})
 }
 all.push(item)
}
assert(all.length===97&&all.filter(r=>!r.offset).length===35&&samples.length===388)
function save(name,rows){fs.writeFileSync(name+'.csv',[Object.keys(rows[0]),...rows.map(Object.values)].join('\n')+'\n')}
save('all',table)
const report=[]
for(let scope of ['all','same','motion'])for(let k of keys){
 const rows=table.filter(r=>scope==='all'||!r.offset&&(scope==='same'||r.art!=='N0278'))
 const obj={scope,metric:k}
 for(let mode of ['Error','Idle','Step']){
 const group=rows.filter(r=>r[k+mode+12]!==''&&r[k+mode+13]!=='')
 obj[mode+'N']=group.length
 for(let rev of [12,13]){
 let v=group.map(r=>Math.abs(r[k+mode+rev]))
 obj[mode+rev]=v.length?fmt(v.reduce((a,b)=>a+b)/v.length):''
 obj[mode+'Max'+rev]=v.length?Math.max(...v):''
 }
 }
 report.push(obj)
}
save('summary',report)
fs.writeFileSync('data.js','const frames='+JSON.stringify(all)+';\n')
for(let r of report.filter(r=>r.scope==='all'))console.log(r.metric,r.ErrorN,r.Error12,r.Error13,'idle',r.Idle12,r.Idle13,'step',r.Step12,r.Step13,r.StepMax13)
