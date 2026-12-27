const fs=require('fs'),assert=require('assert')
let out=[['frame','seconds','previousFrame','region','metric','artDelta','r12Delta','r13Delta','r12DeltaError','r13DeltaError']]
function read(f){let [h,...r]=fs.readFileSync(f+'.csv','utf8').trim().split(/\r?\n/);return r.map(l=>Object.fromEntries(l.split(',').map((v,j)=>[h.split(',')[j],v===''||isNaN(v)?v:+v])))}
for(let part of ['face','eye']){
 let old=read('../v1-turn-r12/'+part+'/measured').filter(v=>v.rev===12)
 let current=read(part+'/measured').filter(v=>v.rev===12)
 assert.deepStrictEqual(current,old)
 let rows=read(part+'/all').filter(r=>!r.offset)
 for(let side of new Set(rows.map(v=>v.screen))){
  let group=rows.filter(v=>v.screen===side)
  assert.equal(group.length,35)
  for(let i=1;i<35;i++){
   let a=group[i-1],b=group[i]
   for(let k of Object.keys(a).filter(k=>k.endsWith('Art'))){
    let key=k.slice(0,-3)
    let values=['Art','12','13'].map(t=>a[key+t]===''||b[key+t]===''?'':+(b[key+t]-a[key+t]).toFixed(3))
    out.push([b.frame,b.time,a.frame,part+'-'+side,key,...values,...values.slice(1).map(x=>x===''||values[0]===''?'':+(x-values[0]).toFixed(3))])
   }
  }
 }
}
fs.writeFileSync('intervals.csv',out.join('\n')+'\n')
console.log('Verified r12, intervals',out.length-1)
