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
 return p[n]=plus(a,r(v))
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
let txt=[names.join(' '),names.map(n=>j[n].parent||'-').join(' ')],log=['motion,frame,maxBoneErrorCm,maxStepCm,stepJoint,maxSecondDiffCm,accJoint,footDriftCm'],out={}
for(let [m,[end,...kf]] of Object.entries(times)){
 let prev,prev2;out[m]=[]
 for(let f=0;f<=end;f++){
 let {p,vars}=pose(m,f),err=0,step=0,acc=0,sn='',an='',foot=0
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
