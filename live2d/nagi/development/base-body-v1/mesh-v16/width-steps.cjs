const fs=require('fs')
const widths=fs.readFileSync('hand-width.csv','utf8').trim().split(/\r?\n/).slice(1).map(line=>line.split(',').map(Number))
const output=['from,to,range,referenceStep,step15,step16,error15,error16']
for (let frame=16;frame<=22;frame++){
 for(const [lo,hi] of [[20,50],[60,100],[20,100]]){
  const rows=widths.filter(r=>r[0]===frame&&r[1]>=lo&&r[1]<=hi)
  if(rows.length!==(hi-lo)/10+1)throw Error('sections')
  const d=rows.map(r=>{
   const prev=widths.find(p=>p[0]===frame-1&&p[1]===r[1])
   const [ref,x,y]=[3,5,7].map(i=>r[i]-prev[i])
   return [ref,x,y,x-ref,y-ref]
  })
  const stats=d[0].map((_,i)=>(d.reduce((s,r)=>s+Math.abs(r[i]),0)/d.length).toFixed(2))
  output.push([frame-1,frame,lo+'-'+hi,...stats].join(','))
 }
}
fs.writeFileSync('width-steps.csv',output.join('\n')+'\n')
