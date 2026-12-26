const fs=require('fs'),assert=require('assert')
function read(f){let [h,...a]=fs.readFileSync(f+'.csv','utf8').trim().split(/\r?\n/);return a.map(s=>Object.fromEntries(s.split(',').map((v,j)=>[h.split(',')[j],v===''||isNaN(v)?v:+v])))}
function save(n,a){fs.writeFileSync(n+'.csv',[Object.keys(a[0]),...a.map(Object.values)].join('\n')+'\n')}
const marks=read('measure'),all=read('../frames').map((f,i)=>({...f,i,rows:marks.filter(m=>m.id===f.id)})),exact=all.filter(f=>!f.offset)
assert(all.length===97&&exact.length===35&&marks.length===578)
const fix=x=>+x.toFixed(3),sub=(x,y)=>x===''||y==null||y===''?'':fix(x-y)
let table=[],summary=[],prev=null
const keys=['edge','x','width','ink','shade','tipX','tipY']
for(let f of all){
 assert(f.rows.length===17&&f.id===all[f.i+f.offset].id&&Math.abs(f.offset)<=1&&fs.existsSync(f.id+'.png'))
 for(let [j,m] of f.rows.entries()){
  let r={frame:f.i,time:f.seconds,ref:f.i+f.offset,offset:f.offset,...m,prevFrame:!f.offset&&prev?prev.i:''}
  for(let k of keys){
   r[k+'Idle']=sub(m[k],all[0].rows[j][k]);r[k+'Step']=f.offset?'':sub(m[k],prev?.rows[j][k])
  }
  table.push(r)
 }
 if(!f.offset)prev=f
}
for(let m of all[0].rows)for(let k of keys){
 let q=table.filter(r=>r.part===m.part&&r.y===m.y&&!r.offset),a=q.slice(1,-1).filter(r=>r[k]!==''),d=q.filter(r=>r[k+'Step']!=='').sort((x,y)=>Math.abs(y[k+'Step'])-Math.abs(x[k+'Step']))[0]
 if(!a.length)continue
 let z=a.map(r=>r[k]),l=a.find(r=>r[k]===Math.min(...z)),h=a.find(r=>r[k]===Math.max(...z))
 let row={part:m.part,y:m.y,metric:k,idle:m[k],n:a.length,mean:fix(z.reduce((x,y)=>x+y)/z.length),min:l[k],minTime:l.time,max:h[k],maxTime:h.time,step:d?.[k+'Step']??'',from:d?all[d.prevFrame].seconds:'',to:d?.time??''}
 summary.push(row)
 if([84,105,240,275,165].includes(m.y)&&['shade','tipX'].includes(k))console.log(Object.values(row).join(' '))
}
save('frames',table);save('summary',summary)
fs.writeFileSync('data.js','const frames='+JSON.stringify(all)+';\n')
