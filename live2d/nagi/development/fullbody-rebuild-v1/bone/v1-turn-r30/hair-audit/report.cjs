const fs=require('fs')
let [h,...ls]=fs.readFileSync('measure.csv','utf8').trim().split(/\r?\n/);let rows=ls.map(l=>Object.fromEntries(l.split(',').map((v,i)=>[h.split(',')[i],v===''?null:isNaN(+v)?v:+v])))
const names=fs.readFileSync('parts.txt','utf8').trim().split(/\r?\n/)
const mean=(a,k)=>a.length?+(a.reduce((s,r)=>s+r[k],0)/a.length).toFixed(2):null
const worst=(a,k)=>a.slice().sort((a,b)=>b[k]-a[k])[0]?.frame
const summary=names.map(part=>{
 let q=rows.filter(r=>r.part==part&&r.frame>0&&r.frame<96)
 let loc=q.filter(r=>r.pixels>=90),col=q.filter(r=>r.commonN>=90),edge=q.filter(r=>r.outerN>=12),inner=q.filter(r=>r.innerN>=12)
 return {part,visible:loc.length,shared:col.length,outerFrames:edge.length,outer:mean(edge,'outerPx'),miss:mean(loc,'nonHairPct'),inside:mean(inner,'innerPx'),dY:mean(col,'dY'),mae:mean(col,'rgbMAE'),near:mean(col,'nearMAE'),dark:mean(col,'inkPctDiff'),light:mean(col,'lightPctDiff'),worstEdge:worst(edge,'outerPx'),worstColor:worst(col,'nearMAE')}
})
fs.writeFileSync('summary.csv',[Object.keys(summary[0]),...summary.map(Object.values)].join('\n')+'\n')
fs.writeFileSync('data.js','const summary='+JSON.stringify(summary)+',rows='+JSON.stringify(rows)+';\n')
