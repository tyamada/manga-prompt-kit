const fs=require('fs'),assert=require('assert')
function read(f){let [h,...rows]=fs.readFileSync(f+'.csv','utf8').trim().split(/\r?\n/);return rows.map(l=>Object.fromEntries(l.split(',').map((v,i)=>[h.split(',')[i],v===''||isNaN(v)?v:+v])))}
const art=read('../v1-turn-r13/hair-art/frames'),old=read('hair26'),now=read('hair27')
const frames=read('frames').map((f,i)=>({...f,i,rows:[]})),keys=['edge','width','x','shade','ink','tipX','tipY']
const diff=(a,b)=>a===''||b===''||a==null||b==null?'':+(a-b).toFixed(3)
assert(art.length===1649&&old.length===1649&&now.length===1649)
const table=art.map((r,i)=>{
 let f=frames[r.frame]
 for(let m of [old[i],now[i]])assert(m.part===r.part&&m.y===r.y&&m.frame===r.frame)
 assert(f.id===r.id&&f.offset===r.offset)
 f.rows.push({art:r,old:old[i],now:now[i]})
 let w={frame:f.i,time:f.seconds,id:r.id,offset:r.offset,part:r.part,y:r.y}
 for(let k of keys){
  w[k+'Art']=r[k];w[k+'ArtStep']=r[k+'Step']
  for(let [n,a] of [[26,old],[27,now]]){
   let v=a[i][k];w[k+n]=v;w[k+'Error'+n]=diff(v,r[k]);w[k+'Step'+n]=diff(v,a[i-17]?.[k])
   w[k+'Idle'+n]=diff(v,a[i%17][k])
   w[k+'IntervalError'+n]=r.prevFrame===''?'':diff(diff(v,a[17*r.prevFrame+i%17][k]),r[k+'Step'])
  }
 }
 return w
})
const summary=[]
for(let j=0;j<17;j++)for(let group of ['same','all'])for(let metric of keys){
 let rows=table.filter((r,i)=>i%17===j&&(group==='all'||!r.offset))
 let w={group,part:rows[0].part,y:rows[0].y,metric}
 for(let s of ['Error','IntervalError','Step','Idle']){
  let valid=rows.filter(r=>[26,27].every(n=>r[metric+s+n]!==''))
  w[s+'N']=valid.length
  for(let n of [26,27]){
   let a=valid.map(r=>Math.abs(r[metric+s+n]))
   w[s+n]=a.length?+(a.reduce((x,y)=>x+y)/a.length).toFixed(3):''
   w[s+'Max'+n]=a.length?Math.max(...a):''
  }
 }
 if(w.ErrorN||w.StepN)summary.push(w)
}
for(let [file,a] of [['all',table],['summary',summary]])fs.writeFileSync(file+'.csv',[Object.keys(a[0]),...a.map(Object.values)].join('\n')+'\n')
fs.writeFileSync('data.js','const frames='+JSON.stringify(frames)+';\n')
for(let v of summary)if(v.group==='same'&&[84,105,240,275].includes(v.y)&&['edge','width','shade','tipY'].includes(v.metric))console.log(v.part,v.metric,v.ErrorN,v.Error26,v.Error27,v.IntervalError26,v.IntervalError27)
const brows=read("brows")
assert(brows.length===388)
fs.appendFileSync("data.js","const brows="+JSON.stringify(brows)+";\n")
const skin=read('skin')
assert(skin.length===194&&brows.filter(v=>v.revision===27).every(v=>v.overHairArea===0))
fs.appendFileSync('data.js','const skinRows='+JSON.stringify(skin)+';\n')
for(let side of ['left','right']){
 const a=skin.filter(v=>v.offset===0&&v.side===side)
 console.log(side,...[26,27].map(n=>a.reduce((s,v)=>s+Math.abs(v.artSkinPercent-v['r'+n+'SkinPercent']),0)/a.length))
}
const edges=read('outline')
const byFrame=frames.map((_,i)=>edges.filter(v=>v.frame===i))
assert(edges.length===776&&byFrame.every(v=>v.length===8))
fs.appendFileSync('data.js','const edgesByFrame='+JSON.stringify(byFrame)+';\n')
const statistics=[]
for(let p of byFrame[0].map(v=>v.part)){
 const rows=edges.filter(v=>v.part===p&&!v.offset&&v.count26&&v.count27)
 const max=rows.reduce((a,b)=>a.mean27>b.mean27?a:b)
 let avg=k=>(rows.reduce((n,v)=>n+v[k],0)/rows.length).toFixed(3)
 statistics.push([p,rows.length,avg('mean26'),avg('mean27'),max.mean27,max.time,max.id])
}
fs.writeFileSync('outline-summary.csv',['part,frames,mean26,mean27,max27,time,id',...statistics].join('\n')+'\n')
const stack=read('stack').filter(v=>v.revision===27)
const stackByFrame=frames.map((_,i)=>stack.filter(v=>v.frame===i&&/^(Under_TurnCap|Hair_SideBack_L|Hair_LongSide_L|Under_TurnTemple_L|Ear_L|Face|Under_Profile|Under_ShortReverse_L|Brow_L|BrowInk_L|Under_Edge_Hair_BangNeedle_L|Hair_ShortEar_L|Hair_BangNeedle_L)$/.test(v.id.replace(/_R$/,"_L"))))
assert(stackByFrame.every(v=>v.length===22))
fs.appendFileSync('data.js','const stackByFrame='+JSON.stringify(stackByFrame)+';\n')
const gaps=read('gaps')
assert(gaps.length===194)
fs.appendFileSync('data.js','const gaps='+JSON.stringify(gaps)+';\n')
const face=read('face')
assert(face.length===97)
fs.appendFileSync('data.js','const faces='+JSON.stringify(face)+';\n')
const faceStats=['point,mae26,mae27,max27,time,id']
for(const field of Object.keys(face[0]).filter(k=>k.startsWith('art')).map(k=>k.slice(3))){
 const exact=face.filter(r=>!r.offset)
 const err=(r,v)=>Math.abs(r['v'+v+field]-r['art'+field])
 const avg=v=>(exact.reduce((s,r)=>s+err(r,v),0)/exact.length).toFixed(3)
 const worst=exact.reduce((a,b)=>err(a,27)>err(b,27)?a:b)
 faceStats.push([field,avg(26),avg(27),err(worst,27).toFixed(3),worst.time,worst.id])
}
fs.writeFileSync('face-summary.csv',faceStats.join('\n')+'\n')
const seams=read('seams'),areas=read('ears')
assert(seams.length===291&&areas.length===291)
const earTable=frames.map((f,i)=>[0,1,2].map(j=>{
 let a=areas[i*3+j],s=seams[i*3+j]
 assert(a.frame===i&&s.frame===i&&a.version===s.revision&&a.id===f.id)
 return [a.leftSkinPct,a.rightSkinPct,s.leftDarkArea,s.rightDarkArea,a.jawDarkPx2]
}))
fs.appendFileSync('data.js','const earTable='+JSON.stringify(earTable)+';\n')
