const fs=require('fs')
const data=fs.readFileSync('contour.csv','utf8').trim().split(/\r?\n/).slice(1).map(l=>l.split(','))
const table=['pose,minAxis,maxAxis,meanError15,meanError16,stepError15,stepError16,bendError15,bendError16']
for(const [pose,a,b] of [['bow-040',468,501],['bow-040',683,716],['bow-040',502,510],['bow-040',674,682],['turn-023',244,268],['turn-072',244,268]]){
 const rows=data.filter(r=>r[0]===pose&&+r[1]>=a&&+r[1]<=b)
 if(rows.length!==b-a+1)throw Error(pose)
 const stats=[]
 for(let order=0;order<=2;order++)for(let col of [3,4]){
  let err=rows.map(r=>+r[col]-Number(r[2]))
  for(let i=0;i<order;i++)err=err.slice(3).map((e,j)=>e-err[j])
  stats.push((err.reduce((s,e)=>s+Math.abs(e),0)/err.length).toFixed(3))
 }
 table.push([pose,a,b,...stats].join(','))
}
fs.writeFileSync('junction.csv',table.join('\n')+'\n')
console.log(table.join('\n'))