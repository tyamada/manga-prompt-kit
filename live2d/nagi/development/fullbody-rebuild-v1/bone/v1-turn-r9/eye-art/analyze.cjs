const fs=require("fs"),assert=require("assert")
function csv(file){let [h,...r]=fs.readFileSync(file+'.csv','utf8').trim().split(/\r?\n/);return r.map(s=>Object.fromEntries(h.split(',').map((k,i)=>{let v=s.split(',')[i];return [k,v===''||isNaN(v)?v:+v]})))}
const marks=csv('measure'),frames=csv('../frames'),sides=['left','right']
const data=frames.map((r,i)=>{
 const ref=i+r.offset
 assert(i===r.total-398&&ref>=0&&ref<=96&&Math.abs(r.offset)<=1)
 const eyes=marks.filter(m=>m.id===r.id)
 assert(eyes.length===2&&eyes.every(m=>m.frame===ref||ref===96&&m.id==='N0278'))
 const alt=marks.filter(m=>m.id!==r.id&&m.frame===ref)
 return {i,time:r.seconds,ref,offset:r.offset,id:r.id,eyes,alt}
})
const same=data.filter(r=>!r.offset)
assert(same.length===35&&data.length===97&&marks.length===72)
const stats=['pupilX','pupilY','upperY','lowerY','lineGap','upperSpan','lowerSpan','upperOuter','upperMiddle','upperInner','lowerInk','lowerOuterInk','lowerInnerInk']
const fix=v=>+v.toFixed(3)
let out=[]
for(let r of data)for(let [k,m] of r.eyes.entries()){
 let prev=same.filter(a=>a.i<r.ref).at(-1)?.eyes[k]
 let obj={frame:r.i,time:r.time,referenceFrame:r.ref,offset:r.offset,art:r.id,screen:m.side}
 for(let key of stats){
   obj[key]=m[key];obj[key+'VsIdle']=m[key]===''||marks[k][key]===''?'':fix(m[key]-marks[k][key])
   obj[key+'VsPreviousArt']=!r.offset&&prev&&prev[key]!==''&&m[key]!==''?fix(m[key]-prev[key]):''
 }
 out.push(obj)
}
function save(file,rows){fs.writeFileSync(file+'.csv',[Object.keys(rows[0]),...rows.map(Object.values)].join('\n')+'\n')}
save('frames',out)
let sums=[]
for(let [key,group] of Object.entries({idle:[same[0]],moving:same.slice(1,-1),mid:same.filter(v=>v.eyes[0].pxPerUnit===3.37775),check:same.filter(v=>v.eyes[0].pxPerUnit>4)})){
 for(let k=0;k<2;k++){
 let record={group:key,n:group.length,screen:sides[k]}
 for(let f of stats){let list=group.map(v=>v.eyes[k][f]).filter(x=>x!=='');record[f]=list.length?fix(list.reduce((x,y)=>x+y,0)/list.length):''}
 sums.push(record)
 }
}
save('summary',sums)
fs.writeFileSync('data.js','const data='+JSON.stringify(data)+';\n')
for(let r of same){
 let [a,b]=r.eyes
 console.log([r.time,r.id,...[a,b].map(m=>[m.pupilY,m.upperMiddle,m.lowerInk,m.lineGap].join('/'))].join(' '))
}
