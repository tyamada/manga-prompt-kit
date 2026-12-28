const fs=require('node:fs'),assert=require('node:assert/strict')
function read(file){
 const [head,...rows]=fs.readFileSync(file+'.csv','utf8').trim().split(/\r?\n/).map(r=>r.split(','))
 return rows.map(row=>Object.fromEntries(head.map((h,i)=>[h,isNaN(+row[i])?row[i]:+row[i]])))
}
const pos=[read('../v1-turn-r76/lines'),read('lines')]
const zones=read('regions')
const result=[['frame','time','mid','end','version','refStart','refMid','refEnd','dx1','dy1','dx2','dy2','maxStepPx','alphaLossStart','alphaLossMid','alphaLossEnd','maxFixedDark','maxFixedWhite','peakBrowMismatch','peakForeheadMismatch']]
for(let frame=0;frame<96;frame++){
 const k=frame*2
 for(const [i,p] of pos.entries()){
  const [a,b,c]=p.slice(k,k+3),v=76+i
  const rows=zones.filter(q=>q.version===v&&q.k>=k&&q.k<=k+2)
  assert.deepEqual(rows.map(r=>r.k),[k,k+1,k+2])
  const dx=b.livex-a.livex,dy=b.livey-a.livey,ex=c.livex-b.livex,ey=c.livey-b.livey
  result.push([frame,...[k,k+1,k+2].map(t=>(t/60).toFixed(4)),v,a.id,b.id,c.id,dx,dy,ex,ey,Math.max(Math.hypot(dx,dy),Math.hypot(ex,ey)).toFixed(3),...rows.map(r=>r.boxAlphaLoss),...['fixedDark','fixedWhite','browMismatch','foreheadMismatch'].map(f=>Math.max(...rows.map(r=>r[f])))])
 }
}
assert.equal(result.length,193)
fs.writeFileSync('transitions.csv',result.map(r=>r.join(',')).join('\n')+'\n')
