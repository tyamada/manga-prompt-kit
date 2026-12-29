const fs=require('fs'),old=require('../motion-v4/frames.json'),now=require('./frames.json')
const table=['version,frame,digit,projectedSpanCm,projectedChainCm,realChainCm']
for(let [v,model]of [[4,old],[5,now]]){
 for(let [m,seq]of Object.entries(model.out))for(let [f,row]of seq.entries()){
 const p=n=>row.slice(11+3*model.names.indexOf(n),14+3*model.names.indexOf(n))
 for(let [i,x]of row.entries())if(x!==old.out[m][f][i]&&(m!=='explain'||f<15||f>35||i<11||!/^(Index|Middle|Ring|Little)(Mid|End|Tip)\.R$/.test(model.names[Math.floor((i-11)/3)])))throw Error(m+f)
 if(m!=='explain'||f<14||f>36)continue
 for(let finger of ['Index','Middle','Ring','Little']){
 const a=['Base','Mid','End','Tip'].map(k=>p(finger+k+'.R'))
 const d=(x,y,full=false)=>Math.hypot(x[0]-y[0],full?x[1]-y[1]:0,x[2]-y[2])
 const chain=full=>a.slice(1).reduce((s,x,i)=>s+d(x,a[i],full),0)
 table.push([v,f,finger,d(a[0],a[3]),chain(false),chain(true)].join(','))
 if(f===25)console.log(v,finger,d(a[0],a[3]).toFixed(3),chain(true).toFixed(3))
 }
 }
}
fs.writeFileSync('lengths.csv',table.join('\n')+'\n')
