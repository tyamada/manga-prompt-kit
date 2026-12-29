const fs=require('node:fs'),assert=require('node:assert/strict')
eval(['samples.js','guide.js'].map(s=>fs.readFileSync(s,'utf8')).join('\n')+'\n('+audit.toString()+')()')
function audit(){
 const ids=Object.keys(scans);assert.equal(ids.length,24)
 let table=['mesh,guides,sections,active,warningTimes,firstK'],total=0
 const point=([a,b,c,d],t)=>mix(mix(mix(a,b,t),mix(b,c,t),t),mix(mix(b,c,t),mix(c,d,t),t),t)
 for(const id of ids){
  const n=spec(id)[1],warn=[]
  total+=n
  assert.equal(scans[id].length,193)
  for(let k=0;k<193;k++){
   const {paths}=build(id,k,n)
   assert(paths.flat(2).every(Number.isFinite))
   const lines=paths.map(spline)
   let bad=false
   for(let j=0;j<lines[0].length;j++){
    for(let t of [0,.25,.5,.75,1]){
     const pts=lines.map(line=>point(line[j],t))
     const l=pts[0],r=pts.at(-1)
     if(pts.slice(1).some(([x,y],i)=>(x-pts[i][0])*(r[0]-l[0])+(y-pts[i][1])*(r[1]-l[1]) < -1e-5))bad=true
    }
   }
   if(bad)warn.push(k)
  }
  table.push([id,n,order[id].length,scans[id].filter(a=>a[0]>=500).length,warn.length,warn[0]].join(','))
 }
 fs.writeFileSync('inventory.csv',table.join('\n')+'\n')
 console.log(total,table)
}
