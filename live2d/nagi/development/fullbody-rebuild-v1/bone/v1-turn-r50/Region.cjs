const fs=require('fs')
const read=f=>fs.readFileSync(f+'.csv','utf8').trim().split(/\r?\n/).slice(1).map(r=>r.split(',').map(Number))
const a=read('zones')
if(a.length!==193*7)throw Error('samples')
let csv=['zone,refOnly,n,meanXor49,meanXor50,loss49,loss50,meanStep49,meanStep50']
for(let z=0;z<4;z++)for(let ref of [true,false]){
 let r=a.filter(x=>Math.floor(x[1]/2)==z&&(!ref||x[2]==0))
 let n=r.length/(z===3?1:2)
 let avg=i=>+(r.reduce((s,x)=>s+x[i],0)/n).toFixed(2)
 csv.push([z,ref,n,...[4,5,6,7,9,10].map(avg)].join(','))
}
console.log(csv.join('\n'))
fs.writeFileSync('region-summary.csv',csv.join('\n')+'\n')
