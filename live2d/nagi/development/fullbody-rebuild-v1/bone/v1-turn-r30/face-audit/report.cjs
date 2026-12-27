const fs=require('fs')
function read(p){let [h,...ls]=fs.readFileSync(p+'.csv','utf8').trim().split(/\r?\n/);return ls.map(l=>Object.fromEntries(l.split(',').map((v,i)=>[h.split(',')[i],v===''?null:isNaN(+v)?v:+v])))}
let rows=read('measure'),hidden=read('hidden'),parts=fs.readFileSync('parts.txt','utf8').trim().split(/\r?\n/),frames=[...new Set(rows.map(r=>r.frame))]
const mean=(a,k)=>a.length?+(a.reduce((s,r)=>s+r[k],0)/a.length).toFixed(2):null
const worst=(a,k)=>a.slice().sort((a,b)=>b[k]-a[k])[0]?.frame
const summary=parts.map(part=>{
 let q=rows.filter(r=>r.part==part&&r.frame>0&&r.frame<96)
 let v=q.filter(r=>r.visible>=36),c=q.filter(r=>r.commonSkin>=90)
 let edge=q.filter(r=>r.edgeCount>=12),flat=q.filter(r=>r.flatN>=90);return {part,edges:edge.length,edgePx:mean(edge,"edgePx"),flat:flat.length,flatR:mean(flat,"flatR"),flatG:mean(flat,"flatG"),flatB:mean(flat,"flatB"),visible:v.length,covered:q.filter(r=>r.covered>0).length,skin:c.length,dR:mean(c,'dR'),dG:mean(c,'dG'),dB:mean(c,'dB'),skinMAE:mean(c,'skinMAE'),all:mean(v,'allMAE'),near:mean(v,'nearMAE'),worst:worst(v,'nearMAE')}
})
fs.writeFileSync('summary.csv',[Object.keys(summary[0]),...summary.map(Object.values)].join('\n')+'\n')
const geom=read('../face').filter(r=>!r.offset),neck=read('../neck').filter(r=>!r.offset&&r.version!=29),ears=read('../ear-rim').filter(r=>!r.offset&&r.version!=29)
fs.writeFileSync('data.js','const '+Object.entries({summary,rows,hidden,parts,frames,geom,neck,ears,gaps:read('gaps').filter(r=>frames.includes(r.frame))}).map(([k,v])=>k+'='+JSON.stringify(v)).join(',')+';\n')
console.log(parts.length,frames.length,geom.length,neck.length,ears.length)
