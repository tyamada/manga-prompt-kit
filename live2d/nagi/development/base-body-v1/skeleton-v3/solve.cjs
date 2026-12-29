const fs=require('fs'),s=require('../skeleton-v2/skeleton.json'),{views,j}=s
const write=(n,d)=>fs.writeFileSync(n,d+'\n')
const old=fs.readFileSync('../skeleton-v2/projection.csv','utf8').trim().split('\n').map(x=>x.split(','))
const dist=fs.readFileSync(process.argv[2]),k=1443/169
// Mirror the same articulated chain. Each link has two direction angles and the fixed v2 length.
let fingers=['Thumb','Index','Middle','Ring','Little','Toe1','Toe2','Toe4','Toe5','Toe']
for(let [id,f] of fingers.entries()){
 let foot=id>=5
 let names=(foot?(id===9?['']:['Base','Tip']):id===0?['Base','Mid','Tip']:['Base','Mid','End','Tip']).map(a=>f+a)
 let init=names.map(n=>{
 let o=j[n+'.R'],[x,y,z]=o.p.map((v,i)=>v-j[o.parent].p[i])
 return [Math.asin(x/o.cm)*180/Math.PI,Math.atan2(foot?-z:y,foot?-y:-z)*180/Math.PI]})
 if(!foot&&id) init=[
 [[25,-53],[-4,0],[13,2],[21,4]],
 [[4,-6],[-6,-1],[14,0],[30,0]],
 [[-15,39],[0,-5],[16,-8],[34,-12]],
 [[-24,60],[5,-8],[22,-12],[37,-16]]][id-1]
 let angles=init.flat()
 function cost(save=false){
 let score=0
 for(let side of [-1,1]){
 let suffix=side===-1?'.R':'.L',p=j[j[names[0]+suffix].parent].p
 for(let [a,n] of names.entries()){
 let o=j[n+suffix],u=angles[2*a]*Math.PI/180,v=angles[2*a+1]*Math.PI/180
 let el=Math.cos(u)*o.cm,h=el*Math.sin(v),w=-el*Math.cos(v)
 let q=[p[0]-side*o.cm*Math.sin(u),p[1]+(foot?w:h),p[2]+(foot?-h:w)]
 if(save)o.p=q
 score+=(angles[2*a]-init[a][0])**2*.25+(angles[2*a+1]-init[a][1])**2*.37
 if(foot&&q[2]<.65)score+=50000
 if(!foot){
 let center=[-3.6,-2.2,-.65,.92,2.12][id]
 score+=Math.pow((q[1]-center)*k,2)*2.4
 if(id===2&&n==='MiddleTip')score+=((q[0]*k*side-190.5)**2+(1530-k*q[2]-931)**2)*250
 }
 for(let [i,r] of views.entries()){
 let x=496+k*(q[0]*r.c-q[1]*r.s),y=1530-k*q[2],px=496+k*(p[0]*r.c-p[1]*r.s),py=1530-k*p[2]
 for(let t=.03125;t<=1;t+=.03125){
 let col=Math.round(px+(x-px)*t),row=Math.round(py+(y-py)*t)-(foot?1400:780)
 let d=dist[((i*2+Number(foot))*200+row)*992+col]
 if(d)score+=(8+d*d)*(i===0?1.8:1)*(foot?2:.25)
 }}
 p=q
 }}
 return score
 }
 for(let step of [10,6,4,3,2,1,.5])for(let run=0;run<3;run++)for(let a=0;a<angles.length;a++){
 let t=angles[a],best=cost(),value=t
 for(let d of [-step,step]){
 if(Math.abs(t+d-init.flat()[a])>24)continue
 angles[a]=t+d;let q=cost()
 if(q<best){best=q;value=t+d}
 }angles[a]=value}
 cost(true)
}
const labels='Shoulder Elbow Wrist Palm Hip Knee Ankle'.split(' ')
let rows=[old[0].join(',')],stats=['view,count,v2mean,v3mean,v3max,worst']
for(let [i,v] of views.entries()){
 let obs={}
 for(let r of old)if(r[0]===v.name&&r[5])obs[r[1]]=r.slice(5,7).map(Number)
 // Midpoints of the visible skin run at y806/855; far hand partly covered.
 if(i===3){obs['Wrist.L']=[364,806];obs['Palm.L']=[360,855]}
 if(i===5){obs['Wrist.R']=[627.5,806];obs['Palm.R']=[632.5,855]}
 if(i===4){obs['Wrist.R']=[679.5,806];obs['Wrist.L']=[311.5,806];obs['Palm.R']=[688.5,855];obs['Palm.L']=[302.5,855]}
 if(i===3)obs['MiddleTip.L']=[371,935]
 if(i===5)obs['MiddleTip.R']=[621,935]
 if(i===4){obs['MiddleTip.R']=[682,935];obs['MiddleTip.L']=[310,935]}
 if(i===3||i===5)obs.Chin=[i===3?542:449,316]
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
