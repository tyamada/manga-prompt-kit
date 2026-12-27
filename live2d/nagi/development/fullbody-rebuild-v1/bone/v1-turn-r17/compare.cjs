const fs=require('fs'),assert=require('assert')
function read(f){let [h,...rows]=fs.readFileSync(f+'.csv','utf8').trim().split(/\r?\n/);return rows.map(l=>Object.fromEntries(l.split(',').map((v,i)=>[h.split(',')[i],v===''||isNaN(v)?v:+v])))}
const art=read('../v1-turn-r13/hair-art/frames'),old=read('hair16'),now=read('hair17')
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
  for(let [n,a] of [[16,old],[17,now]]){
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
  let valid=rows.filter(r=>[16,17].every(n=>r[metric+s+n]!==''))
  w[s+'N']=valid.length
  for(let n of [16,17]){
   let a=valid.map(r=>Math.abs(r[metric+s+n]))
   w[s+n]=a.length?+(a.reduce((x,y)=>x+y)/a.length).toFixed(3):''
   w[s+'Max'+n]=a.length?Math.max(...a):''
  }
 }
 if(w.ErrorN||w.StepN)summary.push(w)
}
for(let [file,a] of [['all',table],['summary',summary]])fs.writeFileSync(file+'.csv',[Object.keys(a[0]),...a.map(Object.values)].join('\n')+'\n')
fs.writeFileSync('data.js','const frames='+JSON.stringify(frames)+';\n')
for(let v of summary)if(v.group==='same'&&[84,105,240,275].includes(v.y)&&['edge','width','shade','tipY'].includes(v.metric))console.log(v.part,v.metric,v.ErrorN,v.Error16,v.Error17,v.IntervalError16,v.IntervalError17)
const brows=read("brows")
assert(brows.length===388)
fs.appendFileSync("data.js","const brows="+JSON.stringify(brows)+";\n")
