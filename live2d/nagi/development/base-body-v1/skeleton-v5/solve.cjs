const fs=require('fs'),s=require('../skeleton-v4/skeleton.json'),{views,j}=s
const write=(n,d)=>fs.writeFileSync(n,d+'\n')
const old=fs.readFileSync('../skeleton-v4/projection.csv','utf8').trim().split('\n').map(x=>x.split(','))
// Smallest symmetric angular corrections evaluated on the same pixel grid as Read.java.
const mask=fs.readFileSync(process.argv[2])
function count(n,q){
 let p=j[j[n].parent].p,bad=0
 for(let [i,v] of views.entries()){
 let xy=([x,y,z])=>[Math.round(+(496+v.k*(v.c*x-v.s*y)).toFixed(3)),Math.round(+(1530-v.k*z).toFixed(3))]
 let [x,y]=xy(q),[u,w]=xy(p),m=Math.ceil(Math.hypot(x-u,y-w))
 for(let a=0;a<=m;a++){
 let cx=Math.round(x+(u-x)*a/m),cy=Math.round(y+(w-y)*a/m)
 if(mask[(i*1586+cy)*992+cx]===0)bad++
 }}
 return bad
}
let log=['joint,angle_x,angle_y,before,after']
for(let base of ['Chin','LittleMid','IndexMid','RingMid','ThumbTip','LittleEnd','RingEnd','IndexEnd','LittleTip','RingTip','IndexTip','IndexBase']){
 let names=base==='Chin'?[base]:[base+'.R',base+'.L']
 let chains=names.map(n=>Object.keys(j).filter(r=>{for(let k=r;k;k=j[k].parent)if(k===n)return true;return false}))
 let baseline=chains.flat().reduce((s,n)=>s+count(n,j[n].p),0)
 if(!baseline)continue
 let best=baseline*10000,result
 let limit=base==='Chin'?2:base==='MiddleTip'?3:10
 for(let x=-limit;x<=limit;x+=.25)for(let y=-limit;y<=limit;y+=.25){
 if(base==='Chin'&&y!==0||x*x+y*y>=best)continue
 let changed={}
 for(let [idx,n] of names.entries()){
 let p=j[j[n].parent].p,a=x*Math.PI/180,b=(idx?-y:y)*Math.PI/180
 for(let key of chains[idx]){
 let [u,v,w]=j[base==="IndexBase"?n:key].p.map((d,k)=>d-p[k])
 let h=v*Math.sin(a)+w*Math.cos(a)
 changed[key]=[p[0]+u*Math.cos(b)+h*Math.sin(b),p[1]+v*Math.cos(a)-w*Math.sin(a),p[2]+h*Math.cos(b)-u*Math.sin(b)]
 if(base==="IndexBase"&&key!==n)changed[key]=changed[key].map((v,k)=>v+j[key].p[k]-j[n].p[k])
 }}
 let bad=0,backup={}
 for(let [key,q] of Object.entries(changed)){backup[key]=j[key].p;j[key].p=q}
 for(let [key,q] of Object.entries(changed))bad+=count(key,q)
 for(let [key,q] of Object.entries(backup))j[key].p=q
 let cost=bad*10000+x*x+y*y
 if(cost<best){best=cost;result={x,y,bad,changed}}
 }
 if(result){
 for(let [key,q] of Object.entries(result.changed))j[key].p=q
 log.push([base,result.x,result.y,baseline,result.bad].join(','))
 }}
write('angles.csv',log.join('\n'))
const labels='Shoulder Elbow Wrist Palm Hip Knee Ankle'.split(' ')
let rows=[old[0].join(',')],stats=['view,count,v4mean,v5mean,v5max,worst']
for(let [i,v] of views.entries()){
 let obs={}
 for(let r of old)if(r[0]===v.name&&r[5])obs[r[1]]=r.slice(5,7).map(Number)
 if(i===3)Object.assign(obs,{'Wrist.R':[625.5,806],'Wrist.L':[364,806],'Palm.R':[633,855],'Palm.L':[360,855],'MiddleTip.R':[632.5,934],'MiddleTip.L':[364.5,934]})
 if(i===5)Object.assign(obs,{'Wrist.R':[627.5,806],'Wrist.L':[365.5,806],'Palm.R':[632,855],'Palm.L':[358,855],'MiddleTip.R':[626.5,934],'MiddleTip.L':[358.5,934]})
 let errors=[]
 for(let [n,o] of Object.entries(j)){
 const rot=([x,y,z])=>[v.c*x-v.s*y,v.s*x+v.c*y,z]
 let p=rot(o.p),x=v.x+v.k*p[0],y=v.b-v.k*p[2],a=obs[n],ref=old.find(r=>r[0]==v.name&&r[1]==n)
 if(!i&&ref[5])a=ref.slice(5,7).map(Number)
 let e=a?Math.hypot(x-a[0],y-a[1]):null
 if(a&&labels.slice(0,7).includes(n.split('.')[0]))errors.push([n,+ref[7],e])
 let diff=o.parent?Math.abs(Math.hypot(...rot(j[o.parent].p).map((q,k)=>q-p[k]))-o.cm):0
 if(diff>1e-10)throw Error(n)
 rows.push([v.name,n,o.parent,x.toFixed(3),y.toFixed(3),...(a?[...a,e.toFixed(2)]:['','','']),o.type,o.cm?.toFixed(6),diff].join(','))
 }
 let mean=k=>(errors.reduce((s,r)=>s+r[k],0)/errors.length).toFixed(2)
 let worst=errors.sort((a,b)=>b[2]-a[2])[0]
 stats.push([v.name,errors.length,mean(1),mean(2),worst[2].toFixed(2),worst[0]].join(','))
}
write('skeleton.json',JSON.stringify(s,null,2));write('projection.csv',rows.join('\n'));write('summary.csv',stats.join('\n'))
