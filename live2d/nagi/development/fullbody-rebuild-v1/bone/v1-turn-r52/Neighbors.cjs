const fs=require('fs')
function read(name){
 const [head,...lines]=fs.readFileSync(name+'.csv','utf8').trim().split(/\r?\n/),keys=head.split(',')
 if(lines.length!==8492)throw Error(name)
 return lines.map(l=>Object.fromEntries(l.split(',').map((v,i)=>[keys[i],v===''?null:isNaN(+v)?v:+v])))
}
const old=read('../v1-turn-r51/locks'),now=read('locks'),light=read('brightness')
const ids=now.slice(0,44).map(r=>r.lock)
const result=['half,seconds,lock,ref,offset,luma51,luma52,width51,width52,edge51,edge52,shape51,shape52']
const rows=[]
function bend(r,k){
 const [l,m,h]=r.map(k)
 return [l,m,h].every(Number.isFinite)?Math.abs(m-(l+h)/2):null
}
for(let i=44;i<now.length-44;i++){
 const take=data=>[data[i-44],data[i],data[i+44]]
 const r=now[i],v=[bend(take(light),p=>p.luma51),bend(take(light),p=>p.luma52)]
 for(let f of [p=>p.pairs?p.width:null,p=>p.samples>p.unmatched?p.shift:null,p=>p.shapeDiff<0?null:p.shapeDiff]){
 v.push(bend(take(old),f),bend(take(now),f))
 }
 rows.push({k:r.half,id:r.lock,v})
 result.push([r.half,r.seconds,r.lock,r.ref,r.offset,...v].join(','))
}
fs.writeFileSync('neighbors.csv',result.join('\n')+'\n')
const table=['lock,sample,metric,n,mean51,mean52,p95_51,p95_52,worst52_seconds']
for(let id of [...ids,'All'])for(let mode of ['all','mid'])for(let j=0;j<8;j+=2){
 const subset=rows.filter(r=>(id==='All'||id===r.id)&&(mode==='all'||r.k%2)&&r.v[j]!=null&&r.v[j+1]!=null)
 if(!subset.length)continue
 const stats=[j,j+1].map(k=>{
 const vals=subset.map(r=>r.v[k]).sort((a,b)=>a-b)
 return [(vals.reduce((x,y)=>x+y)/vals.length).toFixed(5),vals[Math.floor(.95*vals.length)].toFixed(5)]
 })
 const peak=subset.reduce((p,r)=>p.v[j+1]>r.v[j+1]?p:r)
 table.push([id,mode,['luma','width','shift','shape'][j/2],subset.length,stats[0][0],stats[1][0],stats[0][1],stats[1][1],(peak.k/60).toFixed(3)].join(','))
}
fs.writeFileSync('neighbor-summary.csv',table.join('\n')+'\n')
