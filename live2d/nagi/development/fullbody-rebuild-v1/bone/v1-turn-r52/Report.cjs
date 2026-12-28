const fs=require('fs')
const raw=fs.readFileSync('quality.csv','utf8').trim().split(/\r?\n/).slice(1).map(l=>l.split(','))
if(raw.length!==193*7)throw Error("missing")
const table=['group,sample,n,mae51,mae52,gradient51,gradient52,step51,step52,intervalError51,intervalError52,brightLost']
for(const group of ['Crown','Ear','Back','End','All'])for(const sample of ['all','exact','mid']){
 const rows=raw.filter(r=>(group==='All'||r[3].startsWith(group))&&(sample==='all'||(sample==='exact'?+r[1]===0:r[0]%2===1)))
 let avg=col=>{
 let rr=rows.filter(r=>r[col]!==''&&+r[col]>=0)
 if(!rr.length)return ''
 return +(rr.reduce((n,r)=>n+r[col]*r[4],0)/rr.reduce((n,r)=>n+Number(r[4]),0)).toFixed(4)
 }
 table.push([group,sample,rows.length,...[6,7,8,9,10,11,12,13].map(avg),rows.reduce((n,r)=>n+Number(r[14]),0)].join(','))
}
fs.writeFileSync("detail-summary.csv",table.join("\n")+"\n")
console.log(table.filter(v=>v.includes(',all,')).join('\n'))
