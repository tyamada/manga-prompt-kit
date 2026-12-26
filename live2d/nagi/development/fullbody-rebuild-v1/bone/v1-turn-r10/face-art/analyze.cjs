const fs=require("fs"),assert=require("assert")
function csv(file){let [h,...r]=fs.readFileSync(file+'.csv','utf8').trim().split(/\r?\n/);return r.map(s=>Object.fromEntries(h.split(',').map((k,i)=>{let v=s.split(',')[i];return [k,v===''||isNaN(v)?v:+v]})))}
const marks=csv('measure'),frames=csv('../frames'),sides=['left','right','nose','mouth']
const data=frames.map((r,i)=>{
 const ref=i+r.offset
 assert(i===r.total-398&&ref>=0&&ref<=96&&Math.abs(r.offset)<=1)
 const parts=marks.filter(m=>m.id===r.id)
 assert(parts.length===4&&parts.every((m,k)=>m.part===sides[k])&&parts.every(m=>m.frame===ref||ref===96&&m.id==='N0278'))
 const alt=marks.filter(m=>m.id!==r.id&&m.frame===ref)
 return {i,time:r.seconds,ref,offset:r.offset,id:r.id,parts,alt}
})
const same=data.filter(r=>!r.offset)
assert(same.length===35&&data.length===97&&marks.length===144)
const stats='x y width height ink halfWidth drawn gaps first middle last'.split(' ')
const fix=v=>+v.toFixed(3)
let out=[]
for(let r of data)for(let [k,m] of r.parts.entries()){
 let prev=same.filter(a=>a.i<r.ref).at(-1)?.parts[k]
 let obj={frame:r.i,time:r.time,referenceFrame:r.ref,offset:r.offset,art:r.id,screen:m.part}
 for(let key of stats){
   obj[key]=m[key];obj[key+'VsIdle']=m[key]===''||marks[k][key]===''?'':fix(m[key]-marks[k][key])
   obj[key+'VsPreviousArt']=!r.offset&&prev&&prev[key]!==''&&m[key]!==''?fix(m[key]-prev[key]):''
 }
 out.push(obj)
}
function save(file,rows){fs.writeFileSync(file+'.csv',[Object.keys(rows[0]),...rows.map(Object.values)].join('\n')+'\n')}
save('frames',out)
let sums=[]
for(let [key,group] of Object.entries({idle:[same[0]],moving:same.slice(1,-1),mid:same.filter(v=>+v.id.slice(1)>=151&&v.id!=="N0278"),check:same.filter(v=>+v.id.slice(1)<151)})){
 for(let k=0;k<4;k++){
 let record={group:key,n:group.length,screen:sides[k]}
 for(let f of stats){let list=group.map(v=>v.parts[k][f]).filter(x=>x!=='');record[f]=list.length?fix(list.reduce((x,y)=>x+y,0)/list.length):''}
 sums.push(record)
 }
}
save('summary',sums)
fs.writeFileSync('data.js','const data='+JSON.stringify(data)+';\n')
