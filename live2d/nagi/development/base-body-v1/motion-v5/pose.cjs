const fs=require('fs'),{j}=require('../skeleton-v5/skeleton.json'),times=require('../motion-v2/times.json')
const names=Object.keys(j),rest=n=>j[n].p,plus=(a,b)=>a.map((v,i)=>v+b[i]),mul=(a,s)=>a.map(v=>v*s),sub=(a,b)=>plus(a,mul(b,-1)),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),len=a=>Math.hypot(...a),unit=a=>mul(a,1/len(a))
function rot(x=0,y=0,z=0){
 return v=>{
 let [a,b,c]=v
 for(let angle of [z,y,x]){
 let t=angle*Math.PI/180,C=Math.cos(t),S=Math.sin(t)
 ;[a,b,c]=[c,C*a-S*b,S*a+C*b]
 }
 return [a,b,c]
 }
}
// Z, Y, X applied in sequence. Arm angles absolute in world coordinates.
// upper pitch/spread, fore pitch/spread, palm pitch/spread/roll, finger fan, smile, blink
const keys={
wave:[[3,4,10,8,8,7,-5,.05,.07,0],[25,7,64,-18,27,-19,4,.1,.17,1],[16,26,59,42,57,55,-28,.46,.33,0],[15,37,116,32,128,21,-69,.8,.6,0],[18,39,158,-1,170,-7,-91,1,.75,0],[16,38,146,24,169,27,-86,1,.65,0],[9,26,50,47,31,47,-38,.48,.34,0],[4,12,16,21,11,19,-9,.11,.14,0]],
explain:[[6,4,17,5,11,5,-6,.08,.12],[13,6,71,0,59,2,-59,.42,.32],[15,9,74,26,12,72,-131,.83,.42],[14,11,78,32,4,86,-162,.99,.5],[14,11,78,33,3,87,-164,1,.49],[13,10,76,31,7,82,-158,.96,.32],[10,8,49,22,15,47,-97,.64,.24],[5,4,22,12,10,16,-18,.2,.12]],
bow:[[2,3,.64,0],[14,9,.96,.55],[31,14,1,1],[16,10,.97,1],[5,5,.69,.21]],
shift:[[-1.8],[-3.7],[0],[3.6],[1.85]],turn:[[-12],[-31],[-31.2],[-15],[0],[16],[31],[13]],
mouth:[[.08,0],[.18,1],[.53,0],[1,0],[.96,0],[.42,0],[.18,0],[.025,0]]}
function sample(m,f){
 const [end,...kf]=times[m],t=[0,...kf,end],zero=keys[m][0].map(()=>0)
 if(!f||f===end)return zero
 let i=t.findIndex(q=>q>=f)-1,h=t[i+1]-t[i],s=(f-t[i])/h
 return zero.map((_,c)=>{
 let y=[0,...keys[m].map(k=>k[c]),0],d=t.map((x,i)=>(y[i+1]-y[i])/(t[i+1]-x))
 function slope(i){let a=d[i-1],b=d[i];return a*b>0?2*a*b/(a+b):0}
 return y[i]+(y[i+1]-y[i])*s*s*(3-2*s)+h*s*(1-s)*((1-s)*slope(i)-s*slope(i+1))
 })
}
const guides={
 wave:[[28,24,10,63,-13,27,-12,0,.12],[31,20,16,58,9,30,10,-8,.18],[34,14,27,46,32,34,43,-23,.39],[36,12,29,56,39,54,56,-21,.42],[39,10,27,88,18,99,43,-4,.82],[41,10,26,111,11,126,30,-22,.98],[44,14,30,139,0,155,9,-68,1],[46,17,37,154,-2,169,-4,-91,1]],
 explain:[[12,4,6,19,7,7,10,-10,.08],[17,9,12,33,12,16,20,-24,.25],[20,12,14,48,12,31,39,-50,.46],[23,14,13,62,9,56,31,-76,.58],[25,15,11,69,7,68,19,-93,.61],[28,15,10,72,13,42,44,-103,.69],[31,15,9,74,23,18,67,-126,.81]]
}
function adjust(m,f,k){
 let t=guides[m]
 if(!t)return k
 let lo=m==='wave'?27:9,hi=m==='wave'?46:32
 if(f<=lo||f>=hi)return k
 let w=Math.min(1,(f-lo)/(m==="wave"?7:5),(hi-f)/(m==="wave"?6:5));w=w*w*(3-2*w)
 let y=k.slice()
 for(let i=0;i<8;i++){
 let sum=0,n=0
 for(let x=f-6;x<=f+6;x++){
 let b=t.findIndex(r=>r[0]>=x)
 let a=b<0?t.at(-1):t[Math.max(0,b-1)],z=b<=0?a:t[b]
 let q=Math.exp(-.5*((x-f)/(m==="wave"?2.25:1.68))**2)
 sum+=q*(a[i+1]+(z[i+1]-a[i+1])*(x-a[0])/(z[0]-a[0]||1));n+=q
 }
 y[i]+=w*(sum/n-k[i])
 }
 return y
}
// World directions only. Preserve the v5 length of every phalanx.
const before=require('../motion-v3/frames.json').out
const cross=(a,b)=>a.map((_,i)=>a[(i+1)%3]*b[(i+2)%3]-b[(i+1)%3]*a[(i+2)%3])
const hand={
 wave:{
 Palm:[-4,-2,4],
 Thumb:[[1.8,-.4,2.9],[.25,-.15,1],[.36,-.2,1]],
 Index:[[.47,-.25,2.45],[-.43,-.49,1],[-.47,-.54,1],[-.46,-.55,1]],
 Middle:[[-1.28,-.6,1.48],[-.74,-.54,.78],[-.76,-.54,.75],[-.76,-.54,.73]],
 Ring:[[-2.04,-.43,.04],[-.83,-.48,.51],[-.84,-.53,.47],[-.84,-.55,.43]],
 Little:[[-3,-.24,-1.25],[-1,-.54,.22],[-1,-.59,.19],[-1,-.62,.16]]
 },
 explain:{
 Palm:[-2.35,-5.5,-1.45],
 Thumb:[[-2.9,-.62,1.72],[-.89,-.43,.58],[-.75,-.68,.44]],
 Index:[[-2,-1.45,-.14],[-.5,-1,-.22],[-.32,-1,-.55],[.05,-1,-.94]],
 Middle:[[-.68,-1.55,-1.1],[-.37,-1,-.09],[-.22,-1,-.58],[-.04,-.58,-1]],
 Ring:[[.86,-1.46,-1.21],[-.33,-1,-.14],[-.08,-1,-.63],[.01,-.46,-1]],
 Little:[[2.34,-1.56,-1.58],[-.29,-1,-.15],[.02,-.85,-.67],[.07,-.37,-1]]
 }}
function finger(m,f,n,v){
 const w=m==='wave',dt=f-(w?41:25),radius=w?9:10
 if(!hand[m]||(w&&dt>0?dt>=22:Math.abs(dt)>=radius))return v
 const t=(1+Math.cos(Math.PI*dt/radius))/2
 let [,name,seg]=n.match(/^([A-Za-z]+?)(Base|Mid|End|Tip)?\.R$/)
 let target=hand[m][name]
 if(seg)target=target[seg==='Tip'?target.length-1:['Base','Mid','End'].indexOf(seg)]
 if(w&&dt>0){
 const row=before.wave[f],pos=n=>row.slice(11+3*names.indexOf(n),14+3*names.indexOf(n))
 const [x,y,z]=sub(pos("Palm.R"),pos("Wrist.R"))
 const turn=rot(0,45+Math.atan2(x,z)*180/Math.PI)
 const gain=(1+Math.cos(Math.PI*Math.max(0,dt-12)/10))/2
 const goal=turn(target)
 return mul(unit(plus(mul(unit(v),1-gain),mul(unit(goal),gain))),len(v))
 }
 const frame=before[m][w?41:25],p=k=>frame.slice(11+3*names.indexOf(k),14+3*names.indexOf(k))
 const u=unit(sub(p(n),p(j[n].parent))),axis=unit(cross(u,unit(target))),angle=t*Math.acos(dot(u,unit(target)))
 return plus(plus(mul(v,Math.cos(angle)),mul(cross(axis,v),Math.sin(angle))),mul(axis,dot(axis,v)*(1-Math.cos(angle))))
}
function pose(m,f){
 let k=sample(m,f),[bend,nod,fold,blink]=m==='bow'?k:[0,0,0,0],dx=m==='shift'?k[0]:0,yaw=m==='turn'?k[0]:0
 if(m==="wave"&&f>=3&&f<=78)k=k.map((v,i)=>i>=7?v:(6*v+4*(sample(m,f-1)[i]+sample(m,f+1)[i])+sample(m,f-2)[i]+sample(m,f+2)[i])/16)
 k=adjust(m,f,k)
 if(m==="wave"&&f>=29&&f<=44){
 const around=[-2,-1,1,2].map(d=>adjust(m,f+d,sample(m,f+d)))
 const gain=Math.min(1,(f-28)/3,(45-f)/3)
 k=k.map((v,i)=>i>=8?v:v+gain*((around[0][i]+4*around[1][i]+4*around[2][i]+around[3][i])-10*v)/16)
 }
 let open=m==='mouth'?k[0]:k[8]||0
 blink=m==='mouth'?k[1]:blink||k[9]||0
 let torso=rot(bend),head=rot(bend+nod,0,yaw),p={},matrix={},fan=k[7]||0
 function point(n){
 if(p[n])return p[n]
 let b=j[n].parent
 if(!b)return p[n]=plus(rest(n),[dx,0,-.011*dx*dx])
 let a=point(b),r=matrix[b]||rot(),v=sub(rest(n),rest(b))
 if(n==='Lumbar')r=torso
 if(n==='Head')r=head
 if(n==='Chin')r=w=>head(rot(open*2)(w))
 let side=n.endsWith('.R')?1:-1
 if(/^(Elbow|Wrist|Palm)\./.test(n)){
 let i=n.startsWith('E')?0:n.startsWith('W')?2:4
 if(side===1&&k.length>=9)r=rot(-k[i],k[i+1],i===4?k[6]:0)
 else r=rot(-fold*[10,23,13][i/2]+bend*[1,.54,.4][i/2],-side*fold*[6,23,6][i/2],0)
 }
 let digit=['Thumb','Index','Middle','Ring','Little'].findIndex(t=>n.startsWith(t))
 if(side===1&&digit>=0&&fan&&!n.includes('Base')){
 let u=unit([digit===0?.26:0,[-.72,-.29,-.025,.11,.35][digit],-1])
 v=mul(unit(plus(mul(unit(v),1-fan),mul(u,fan))),len(v))
 }
 matrix[n]=r
 return p[n]=plus(a,side===1&&(digit>=0||n==="Palm.R")?finger(m,f,n,r(v)):r(v))
 }
 names.forEach(point)
 if(dx)for(let s of ['.R','.L']){
 let h='Hip'+s,l='Knee'+s,a='Ankle'+s
 let v=sub(rest(a),p[h]),D=len(v),u=unit(v),w=sub(rest(l),rest(h)),u0=unit(sub(rest(a),rest(h))),pole=unit(sub(w,mul(u0,dot(w,u0))))
 let x=(D*D+dot(w,w)-len(sub(rest(a),rest(l)))**2)/(2*D)
 p[l]=plus(p[h],plus(mul(u,x),mul(unit(sub(pole,mul(u,dot(pole,u)))),Math.sqrt(dot(w,w)-x*x))))
 for(let n of names)if(n.endsWith(s)&&rest(n)[2]<20)p[n]=rest(n)
 }
 if(!f||times[m][0]===f)for(let n of names)p[n]=rest(n)
 return {p,vars:[open,blink,...[[1,0,0],[0,1,0],[0,0,1]].flatMap(head)]}
}
function smoothed(m,f){
 let now=pose(m,f),w=m==='wave',center=w?41:25,radius=w?(f>41?23:10):11,d=Math.abs(f-center)
 if(!(w||m==='explain')||d>=radius)return now
 let stack=[]
 const size=w?4:8
 for(let i=-size;i<=size;i++)stack.push(pose(m,f+i).p)
 let visited=new Set()
 function update(n){
 if(visited.has(n)||!/^(Palm|Index|Middle|Ring|Little|Thumb).*\.R$/.test(n))return
 let b=j[n].parent
 update(b)
 let weights=w?[1,8,28,56,70,56,28,8,1]:[1,16,120,560,1820,4368,8008,11440,12870,11440,8008,4368,1820,560,120,16,1]
 let sum=stack.reduce((s,row,i)=>plus(s,mul(sub(row[n],row[b]),weights[i]/(w?256:65536))),[0,0,0])
 let alpha=Math.min(1,(radius-d)/3)
 let v=plus(mul(sum,alpha),mul(sub(stack[size][n],stack[size][b]),1-alpha))
 now.p[n]=plus(now.p[b],mul(unit(v),j[n].cm))
 visited.add(n)
 }
 names.forEach(update)
 // Rotate four whole fingers about their bases. Keep all relative bends.
 if(m==='explain'&&d<11){
 const q=Math.max(0,Math.min(1,(f-14)/5,(36-f)/4))
 const gain=q*q*(3-2*q)
 for(let [digit,angle] of Object.entries({Index:5,Middle:9,Ring:10,Little:9})){
 const origin=now.p[digit+'Base.R']
 for(let segment of ['Mid','End','Tip']){
 const n=digit+segment+'.R'
 now.p[n]=plus(origin,rot(-gain*angle)(sub(now.p[n],origin)))
 }
 }
 }

 return now
}
let txt=[names.join(' '),names.map(n=>j[n].parent||'-').join(' ')],log=['motion,frame,maxBoneErrorCm,maxStepCm,stepJoint,maxSecondDiffCm,accJoint,footDriftCm'],out={}
for(let [m,[end,...kf]] of Object.entries(times)){
 let prev,prev2;out[m]=[]
 for(let f=0;f<=end;f++){
 let {p,vars}=smoothed(m,f),err=0,step=0,acc=0,sn='',an='',foot=0
 for(let n of names){
 let b=j[n].parent
 if(b)err=Math.max(err,Math.abs(len(sub(p[n],p[b]))-j[n].cm))
 if(rest(n)[2]<20)foot=Math.max(foot,len(sub(p[n],rest(n))))
 if(prev){let v=sub(p[n],prev[n]);if(len(v)>step){sn=n;step=len(v)}
 if(prev2){let a=len(sub(v,sub(prev[n],prev2[n])));if(a>acc){acc=a;an=n}}}
 }
 if(!(err<1e-6&&foot<1e-6))throw Error([m,f,err,foot])
 log.push([m,f,err,step,sn,acc,an,foot].join(','))
 if(require("./times.json")[m].slice(1).includes(f))txt.push([m+'-'+String(f).padStart(3,'0'),...vars,...names.flatMap(n=>p[n])].join(' '))
 out[m].push([...vars,...names.flatMap(n=>p[n])].map(v=>+v.toFixed(9)))
 prev2=prev;prev=p
 }
}
fs.writeFileSync('poses.txt',txt.join('\n')+'\n')
fs.writeFileSync('frames.json',JSON.stringify({names,out})+'\n')
fs.writeFileSync('continuity.csv',log.join('\n')+'\n')
