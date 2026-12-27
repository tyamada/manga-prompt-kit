const fs=require('fs'), assert=require('assert')
const records=fs.readFileSync('forehead.csv','utf8').trim().split(/\r?\n/).slice(1)
assert(records.length===97*2*58*2)
const map=Array.from({length:97},()=>({L:[],R:[]}))
for(let row of records){
 let [i,off,v,y,s,name,x,a]=row.split(',')
 let p=map[i];p.offset=+off
 let point=p[s][y-32]??=[+a]
 point[v-31]=+x;point[v-29]=name
}
const table=['frame,offset,side,version,mae,peakExcess,peakY,layer,maxLocalBulge,stepError']
const avg=a=>a.reduce((s,x)=>s+x,0)/a.length
const round=x=>x.toFixed(3)
for(let [i,p] of map.entries())for(let side of ['L','R'])for(let v of [1,2]){
 const a=p[side],diff=a.map(r=>r[v]-r[0]),max=Math.max(...diff),j=diff.indexOf(max)
 let bulge=Math.max(...diff.slice(6,-6).map((x,k)=>x-(diff[k]+diff[k+12])/2))
 let step=i?avg(a.map((r,k)=>Math.abs(diff[k]-map[i-1][side][k][v]+map[i-1][side][k][0]))):0
 table.push([i,p.offset,side,v+31,round(avg(diff.map(Math.abs))),round(max),j+32,a[j][v+2],round(bulge),round(step)].join(','))
}
fs.writeFileSync('forehead-summary.csv',table.join('\n')+'\n')
fs.writeFileSync('forehead.js','const edgesAtY='+JSON.stringify(map)+'\n')
for(let v of [32,33]){
 let rows=table.slice(1).map(x=>x.split(',')).filter(r=>+r[3]===v&&!+r[1])
 console.log(v,[4,5,8].map(k=>round(avg(rows.map(r=>+r[k])))),rows.filter(r=>r[0]==23&&r[2]=='L'||r[0]==72&&r[2]=='R').map(r=>r.join(',')))
}
