const fs=require('fs'),s=require('../skeleton-v1/skeleton.json'),{views,j}=s
const write=(n,d)=>fs.writeFileSync(n,d+'\n')
const old=fs.readFileSync('../skeleton-v1/projection.csv','utf8').trim().split('\n').map(x=>x.split(','))
// Rest-space rotations in degrees; propagate each pivot through its descendants.
function swing(key,a,b,deg){
 let p=j[key].parent,o=j[p].p,t=deg*Math.PI/180
 for(let [n,{p}] of Object.entries(j)){
 let q=n
 while(q&&q!==key)q=j[q].parent
 if(!q)continue
 let u=p[a]-o[a],v=p[b]-o[b]
 p[a]=o[a]+u*Math.cos(t)-v*Math.sin(t);p[b]=o[b]+u*Math.sin(t)+v*Math.cos(t)
 }}
for(let d of [-1,1]){
 let r=d<0?'.R':'.L'
 swing('Wrist'+r,0,2,-d*1.25)
 swing('Palm'+r,0,2,d*1.3)
 for(let finger of ['Index','Middle','Ring','Little']){
 swing(finger+'Base'+r,0,1,d*10)
 swing(finger+'End'+r,0,2,-d*8)
 swing(finger+'Tip'+r,0,2,-d*10)
 }
 swing('ThumbMid'+r,0,2,-d*9)
 for(let k of [1,2,4,5])swing('Toe'+k+'Tip'+r,1,2,k===5?14:6)
}
// Coordinates measured on the two new model sheets. Paired x in anatomical R,L order.
const dist=fs.readFileSync(process.argv[2])
for(let v of views){v.x=496;v.k=1443/169;v.b=1530}
for(let f of ['Thumb','Index','Middle','Ring','Little','Toe1','Toe2','Toe4','Toe5']){
 let foot=f.startsWith('Toe')
 let params=Object.keys(j).filter(k=>k.startsWith(f)&&k.endsWith('.R')).flatMap(n=>[[n,0,foot?1:2,0],[n,1,2,0]])
 function cost(){
 let score=0
 for(let [n,a,b,theta] of params){
 score+=theta**2*(n.includes('Base')?.49:.17)
 if(a!==0)continue
 for(let s of ['.R','.L']){
 let o=j[n.slice(0,-2)+s],p=j[o.parent].p
 for(let [i,v] of views.entries()){
 for(let t of [.25,.5,.75,1]){
 let [x,y,z]=o.p.map((q,k)=>p[k]+t*(q-p[k]))
 let u=Math.round(496+v.k*(v.c*x-v.s*y)),r=Math.round(1530-v.k*z)-(foot?1400:780)
 let d=dist[((i*2+Number(foot))*200+r)*992+u]
 if(f==="Middle"&&n.includes("Tip")&&t===1){let a=i===0?[s===".R"?305:686,931]:null;if(a)score+=110*((u-a[0])**2+(r+780-a[1])**2)}
 score+=d*d*(i===0?2:1)
 }
 }
 }}
 return score
 }
 function shift([n,a,b],dt){
 swing(n,a,b,dt);swing(n.replace('.R','.L'),a,b,a===0?-dt:dt)
 }
 for(let step of [8,5,3,2,1])for(let p of params){
 let best=cost(),opt=0
 for(let dt of [-step,step]){
 if(Math.abs(dt+p[3])>18)continue
 shift(p,dt);p[3]+=dt;let q=cost();shift(p,-dt);p[3]-=dt
 if(q<best){opt=dt;best=q}
 }
 shift(p,opt);p[3]+=opt
 }
}


const art=[
null,
[208, [140,260],[134,268],[121,292],[123,296],[176,240],[174,235],[169,229],[128,285]],
[213,[198,0],[198,0],[211,0],[217,0],[214,0],[216,0],[203,0],[219,0]],
[574,[626,514],[634,517],[665,494],[668,493],[611,548],[606,545],[601,539],[658,506]],
[664,[751,576],[762,565],[791,537],[793,535],[711,617],[709,618],[711,615],[779,549]],
[953,[1014,904],[1014,900],[1036,865],[1038,861],[983,924],[985,923],[990,928],[1024,874]],
[1114,[0,1132],[0,1130],[0,1110],[0,1106],[0,1115],[0,1110],[0,1122],[0,1104]],
[1325,[1275,1396],[1268,1402],[1241,1413],[1239,1414],[1295,1359],[1305,1363],[1306,1367],[1250,1406]]
]
const labels='Shoulder Elbow Wrist Palm Hip Knee Ankle MiddleTip'.split(' ')
let rows=[old[0].join(',')],grid=['name,sheet,y_from,y_to,center,scale'],stats=['view,count,v1mean,v2mean,v2max,worst']
for(let [i,v] of views.entries()){
 let diag=i%2,side=i===2||i===6,d=art[i],obs={}
 if(i){
 // Piecewise vertical registration at common costume and pose levels.
 let sy=diag?[25,175,235,372,470,501,539,590,676,924,1000]:[42,210,284,434,548,590,633,side?696:686,780,1068,1148]
 let ty=[87,313,415,604,757,806,855,935,1054,1418,1530]
 let offset=[
 [],[-7,-7,2,3,1,0,0,-4,-3,2,-6],
 [-3,-3,0,0,0,0,0,0,0,3,3],
 [2,2,6,10,9,6,5,4,1,5,5],
 [0,0,0,0,0,0,0,0,0,0,0],
 [2,2,-5,-5,-3,-2,-2,-2,0,-1,-1],
 [2,2,2,0,0,-1,-1,-2,-4,-3,-3],
 [8,8,1,1,0,4,5,6,5,2,10]][i]
 let sc=diag?[1.47,1.47,1.38,i===3||i===5?1.56:1.45,i===3||i===5?1.54:1.45,1.52,1.56,1.5,1.42,1.41,1.41]:side?Array(11).fill(1.29):[1.29,1.29,1.31,1.37,1.42,1.45,1.48,1.47,1.32,1.27,1.27]
 let cx=offset.map(o=>d[0]+o)
 for(let k=0;k<sy.length;k++)grid.push([v.name,diag?'diagonal':'axial',sy[k],ty[k],cx[k],sc[k]].join(','))
 for(let [k,key] of labels.entries()){
 let idx=[2,3,5,6,4,8,9,7][k]
 d[k+1].forEach((x,l)=>{
 if(!x)return
 let y=ty[idx]
 if(k===6)y+=4
 if(k===7)y+=diag?-1:0
 obs[key+(l?'.L':'.R')]=[Math.round(496+(x-cx[idx])*sc[idx]),y]
 })
 }
 v.x=496;v.t=87;v.b=1530;v.k=1443/169
 }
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
write('skeleton.json',JSON.stringify(s,null,2));write('projection.csv',rows.join('\n'));write('grid.csv',grid.join('\n'));write('summary.csv',stats.join('\n'))
