const fs=require('fs')
for(let v of ['../motion-v2','.']){
let a=fs.readFileSync(v+'/continuity.csv','utf8').trim().split('\n').map(l=>l.split(','))
for(let [m,l,h]of [['wave',36,41],['wave',27,48],['explain',17,25],['explain',9,33]]){
let b=a.filter(r=>r[0]==m&&+r[1]>=l&&+r[1]<=h)
console.log(v,m,l,...[3,5].map(i=>{let q=b.sort((u,v)=>v[i]-u[i])[0];return q[1]+'='+Number(q[i]).toFixed(3)}))
}}
const {out,names}=require('./frames.json'),old=require('../motion-v2/frames.json').out
const rows=['motion,frame,joint,v2x,v2y,v2z,v3x,v3y,v3z,v2step,v3step,v2secondDiff,v3secondDiff']
const diff=(a,b)=>a.map((v,i)=>v-b[i]),length=a=>Math.hypot(...a)
for(let [m,frames] of Object.entries(out)){
 let changed=[]
 frames.forEach((r,f)=>{
 let a=old[m][f]
 if(r.some((v,i)=>v!==a[i]))changed.push(f)
 if(r.slice(0,11).some((v,i)=>v!==a[i]))throw Error('expression')
 for(let [i,n]of names.entries()){
 let start=11+3*i,xyz=(set,t)=>set[m][t].slice(start,start+3)
 let ok=n.endsWith('.R')&&/^(Elbow|Wrist|Palm|Thumb|Index|Middle|Ring|Little)/.test(n)
 if(length(diff(xyz(out,f),xyz(old,f)))&&!ok)throw Error(n)
 if(!ok||f<2||!['wave','explain'].includes(m))continue
 let speed=(set,t)=>diff(xyz(set,t),xyz(set,t-1))
 let acc=set=>length(diff(speed(set,f),speed(set,f-1)))
 rows.push([m,f,n,...xyz(old,f),...xyz(out,f),length(speed(old,f)),length(speed(out,f)),acc(old),acc(out)].join(','))
 }
 })
 console.log(m,changed.length,changed[0],changed.at(-1))
}
fs.writeFileSync('arm.csv',rows.join('\n')+'\n')
