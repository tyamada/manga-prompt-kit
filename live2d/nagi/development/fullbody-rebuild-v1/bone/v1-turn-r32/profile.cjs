const fs=require('fs'),assert=require('assert')
function read(name){
 const [h,...lines]=fs.readFileSync(name+'.csv','utf8').trim().split(/\r?\n/)
 return lines.map(l=>Object.fromEntries(l.split(',').map((x,i)=>[h.split(',')[i],isNaN(x)?x:+x])))
}
const ear=read('ears'),face=read('face')
assert(ear.length===291&&face.length===97)
let rows=['frame,time,id,offset,metric,art,v31,v32,abs31,abs32,step31,step32']
const samples={}
for(let i=0;i<97;i++){
 const f=face[i],a=ear.slice(i*3,i*3+3)
 assert(a.every(r=>r.frame===i&&r.id===f.id)&&a.map(r=>r.version).join()==='art,31,32')
 for(let k of ['leftSkinPct','rightSkinPct','jawDarkPx2','L135','L141','R135','R141','ChinX','ChinY']){
  let [ref,x,y]=k in a[0]?a.map(r=>r[k]):['art','v31','v32'].map(n=>f[n+k])
  let track=samples[k]??=[],p=track[i-1]
  let row=[i,f.time,f.id,f.offset,k,ref,x,y,Math.abs(ref-x),Math.abs(ref-y),p?x-p[6]:'',p?y-p[7]:'']
  track.push(row)
  rows.push(row.map(z=>typeof z==='number'?+z.toFixed(3):z).join(','))
 }
}
for(let [k,list] of Object.entries(samples)){
 const q=list.filter(r=>r[3]===0)
 assert(q.length===35)
 console.log(k,...[8,9].map(j=>(q.reduce((n,r)=>n+r[j],0)/35).toFixed(3)))
}
fs.writeFileSync('profile.csv',rows.join('\n')+'\n')
