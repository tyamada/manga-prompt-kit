'use strict';
function createKoyomi(model){
const {nodes}=model, keys=Object.keys(nodes), sides=['.R','.L'],axes=[], offsets={}, parents={};
const I=[1,0,0,0,1,0,0,0,1],zero=[0,0,0],pi=Math.PI;
const add=(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]],sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],mul=(a,t)=>[a[0]*t,a[1]*t,a[2]*t];
const mix=(a,b,t)=>[a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]),a[2]+t*(b[2]-a[2])];
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const dist=(a,b)=>(a[0]-b[0])**2+(a[1]-b[1])**2+(a[2]-b[2])**2;
const unit=a=>mul(a,1/Math.sqrt(dot(a,a))),clamp=(x,l,h)=>Math.max(l,Math.min(h,x));
const mv=(m,[x,y,z])=>[m[0]*x+m[1]*y+m[2]*z,m[3]*x+m[4]*y+m[5]*z,m[6]*x+m[7]*y+m[8]*z];
function mm(a,b){let c=[];for(let j=0;j<9;j+=3)for(let k=0;k<3;k++)c.push(a[j]*b[k]+a[j+1]*b[k+3]+a[j+2]*b[k+6]);return c}
function rot([x,y,z],d){let s=Math.sin(d*pi/180),c=Math.cos(d*pi/180),h=1-c;
 return [c+x*x*h,x*y*h-z*s,x*z*h+y*s,x*y*h+z*s,c+y*y*h,y*z*h-x*s,x*z*h-y*s,y*z*h+x*s,c+z*z*h]}
function region(k){
 const left=k.endsWith('.L');
 if(/^(Hip|Knee|Ankle|Ball)/.test(k))return left?8:4;
 if(/^(Shoulder|Elbow|Wrist|Clavicle)/.test(k))return left?2:1;
 if(/^(Palm|Thumb|Index|Middle|Ring|Little)/.test(k))return left?32:16;
 if(/^(Neck|Head)/.test(k))return 64;
 return /^(Eye|Jaw)/.test(k)?256:128
}
for(let k of keys){offsets[k]=axes.length;parents[k]=nodes[k].parent;for(let a of nodes[k].axes)axes.push({...a,k,bit:region(k)})}
function fk(q){
 const p={},r={};let i=0;
 for(let k of keys){let j=parents[k],m=r[j]||I;p[k]=add(p[j]||zero,mv(m,nodes[k].local));
 for(let a of nodes[k].axes){let v=q[i++];if(v)m=mm(m,rot(a.axis,v))}
 r[k]=m}
 return {p,r}
}
const B=['Head','Torso','Belt',...sides.flatMap(s=>['Upper','Fore','Hand','Thigh','Shin','Foot'].map(k=>k+s))];
const bits=[64,128,128,1,1,17,4,4,4,2,2,34,8,8,8];
function body(p,r){
 let b=B.map(()=>[]),blocked=0;
 function put(i,a,w){b[i].push([a,w])}
 put(0,p.Skull,94);put(0,add(p.Head,mv(r.Head,[0,16,14])),64);
 for(let [k,y,z,w,x] of [['Thorax',-14,14,54,32],['Chest',0,2,68,22],['Spine',12,0,65,17],['Waist',49,3,68,29],['Pelvis',12,1,80,46]])
 for(let dx of [-x,0,x])put(k==='Pelvis'?2:1,add(p[k],mv(r[k],[dx,y,z])),w);
 for(let side=0;side<2;side++){
 let s=sides[side],i=3+6*side;
 function chain(g,k,l,u,w){for(let j=0;j<u.length;j++)put(i+g,mix(p[k+s],p[l+s],u[j]),w[j])}
 chain(0,'Shoulder','Elbow',[.18,.36,.54,.72,.9],[31,31,31,29,27]);
 chain(1,'Elbow','Wrist',[0,.22,.44,.66,.85,1],[26,29,28,24,21,18]);
 chain(2,'Wrist','Palm',[.55,1],[23,29]);
 let fingers=[];
 for(let f of ['Thumb','Index','Middle','Ring','Little']){
 let v=['Base','Prox','Dist','Tip'].map(j=>p[f+j+s]);
 for(let j=0;j<4;j++){put(i+2,v[j],10-j);if(j>1&&dist(v[j],p['Palm'+s])<22.2**2)blocked|=16<<side}
 for(let j=0;j<3;j++)v.push(mix(v[j],v[j+1],.5));
 for(let u of fingers)for(let a of u)for(let c of v)if(dist(a,c)<12.15**2)blocked|=16<<side;
 fingers.push(v)}
 chain(3,'Hip','Knee',[.1,.26,.43,.6,.76,.91],[65,64,56,51,45,41]);
 chain(4,'Knee','Ankle',[0,.16,.32,.49,.65,.82,1],[40,42,43,40,33,26,23]);
 chain(5,'Ankle','Heel',[.35,.7],[29,35]);chain(5,'Heel','Toe',[.16,.34,.52,.7,.86],[33,33,33,33,33]);put(i+5,p['Toe'+s],18)
 }
 for(let i=0;i<b.length;i++)for(let j=i+1;j<b.length;j++){
 let adjacent=j===i+1&&[3,6,9,12].includes(i);
 if(i===1&&j===2||i===2&&(j===6||j===12)||j===i+1&&[4,7,10,13].includes(i))continue;
 outer:for(let u=0;u<(adjacent?3:b[i].length);u++){
 let a=b[i][u];
 for(let v=adjacent?3:i===1&&(j===6||j===12)?1:0;v<b[j].length;v++){
 let c=b[j][v];if(dist(a[0],c[0])<(a[1]+c[1]+.6)**2){blocked|=bits[i]|bits[j];break outer}
 }}
 }
 return {b,blocked}
}
const sizes=[20,6,8,33,8,33],pb=[128,128,1,4,2,8],cs=[],sn=[];
for(let j=0;j<20;j++){cs.push(Math.cos(pi*j/10));sn.push(Math.sin(pi*j/10))}
function ring(c,m,w,d){
 let out=[];
 for(let i=0;i<20;i++){let u=w*cs[i],v=d*sn[i];out.push([c[0]+m[0]*u+m[2]*v,c[1]+m[3]*u+m[5]*v,c[2]+m[6]*u+m[8]*v])}
 return out
}
function basis(a,b,t){
 let x=unit(mix([a[0],a[3],a[6]],[b[0],b[3],b[6]],t)),z=mix([a[2],a[5],a[8]],[b[2],b[5],b[8]],t);
 let y=unit(cross(z,x));z=cross(x,y);
 return [x[0],y[0],z[0],x[1],y[1],z[1],x[2],y[2],z[2]]
}
function cloth(p,r,q,last){
 let shirt=[],belt=[],parts=[shirt,belt],spine=['Neck','Thorax','Chest','Spine','Waist','Pelvis'];
 let frames=spine.map(k=>basis(r[parents[k]]||r[k],r[k],.5));
 let widths=[36,107,92,83,113,128],depths=[36,63,77,67,80,89];
 for(let i=0;i<5;i++)for(let j=0;j<4;j++){
 let t=j/4;shirt.push(ring(mix(p[spine[i]],p[spine[i+1]],t),basis(frames[i],frames[i+1],t),widths[i]*(1-t)+widths[i+1]*t,depths[i]*(1-t)+depths[i+1]*t))}
 const up=mv(r.Pelvis,[0,1,0]),hem=shirt[19];
 let lift=new Float64Array(20);
 for(let s of sides){
 let sh='Shoulder'+s,el='Elbow'+s,h='Hip'+s,k='Knee'+s,a='Ankle'+s,sl=[],leg=[];
 parts.push(sl,leg);
 for(let [t,w,offset] of [[-.135,13,0],[-.08,28,0],[0,35,0],[.1,37,1],[.23,36,5],[.37,34,12],[.5,33,12],[.62,34,10]]){
 let c=add(mix(p[sh],p[el],t),mv(r.Thorax,[offset*(s==='.R'?-1:1),0,0]));
 sl.push(ring(c,r[sh],w,w))}
 let table=[[0,66,76],[.2,66,77],[.55,53,60],[.9,43,49],[1,41,46],[1.28,44,47],[1.6,39,39],[1.92,26,31],[2,25,30]];
 for(let j=0;j<=32;j++){
 let t=j/16,z=1;while(table[z][0]<t)z++;
 let l=table[z-1],u=table[z],v=(t-l[0])/(u[0]-l[0]);
 let c=t<=1?mix(p[h],p[k],t):mix(p[k],p[a],t-1);
 let m=mm(r[h],rot([1,0,0],q[offsets[k]]*clamp(t-.5,0,1)));
 leg.push(ring(c,m,l[1]*(1-v)+u[1]*v,l[2]*(1-v)+u[2]*v))}
 for(let i=0;i<20;i++)for(let j=0;j<6;j++)for(let v of leg[j]){
 let d=sub(v,hem[i]),y=dot(d,up);
 lift[i]=Math.max(lift[i],y+7-.002*(dot(d,d)-y*y))}
 }
 for(let j=0;j<3;j++)lift=lift.map((v,i)=>Math.max(v,.5*(lift[(i+19)%20]+lift[(i+1)%20])));
 // Fast upward response for clearance, damped release follows the pelvis.
 if(last)lift=lift.map((v,i)=>Math.max(v,last[i]+.28*(v-last[i])));
 let low=ring(add(p.Pelvis,mul(up,-57)),r.Pelvis,116,81);
 for(let i=0;i<20;i++){
 let d=mul(up,lift[i]),top=shirt[7][i],span=Math.max(1,dot(sub(top,hem[i]),up));
 for(let j=8;j<=19;j++)shirt[j][i]=add(shirt[j][i],mul(d,clamp(dot(sub(top,shirt[j][i]),up)/span,0,1)));
 low[i]=add(low[i],mul(d,.60))}
 belt.push(hem);
 for(let j=1;j<5;j++){
 let delta=ring(zero,r.Pelvis,[0,119,127,130,133][j],[0,86,90,91,91][j]);
 belt.push(hem.map((v,i)=>add(mix(v,low[i],j/5),mul(delta[i],[0,.03,.07,.085,.08][j]))))}
 belt.push(low);
 return {parts,lift}
}
const targets=[[4,5,10,11,6,12,7,8,13,14],[4,5,10,11],[0,11,10,6,12,7,13],[5,11,13,12,4,10,0],[0,5,4,6,12,7,13],[5,11,7,6,4,10,0]];
const ref=(()=>{let q=new Float64Array(axes.length),{p,r}=fk(q);return cloth(p,r,q).parts})();
function apart(a,b){return a[3]<b[0]||a[0]>b[3]||a[4]<b[1]||a[1]>b[4]||a[5]<b[2]||a[2]>b[5]}
function box(){return [1e6,1e6,1e6,-1e6,-1e6,-1e6]}
function extend(a,p){for(let k=0;k<3;k++){if(a[k]>p[k])a[k]=p[k];if(a[k+3]<p[k])a[k+3]=p[k]}}
function sep(d,a,b,c,x,y,z){
 let A=dot(d,a),B=dot(d,b),C=dot(d,c),X=dot(d,x),Y=dot(d,y),Z=dot(d,z);
 return Math.max(A,B,C)<Math.min(X,Y,Z)||Math.max(X,Y,Z)<Math.min(A,B,C)
}
function hit(a,b,c,x,y,z){
 if(a===x||a===y||a===z||b===x||b===y||b===z||c===x||c===y||c===z)return false;
 let u=sub(b,a),v=sub(c,b),n=cross(u,v);
 if(sep(n,a,b,c,x,y,z))return false;
 let j=sub(y,x),k=sub(z,y),m=cross(j,k);
 if(sep(m,a,b,c,x,y,z))return false;
 let E=[u,v,sub(a,c)],F=[j,k,sub(x,z)];
 for(let e of E)for(let f of F)if(sep(cross(e,f),a,b,c,x,y,z))return false;
 for(let e of E)if(sep(cross(n,e),a,b,c,x,y,z))return false;
 for(let f of F)if(sep(cross(m,f),a,b,c,x,y,z))return false;
 return true
}
function intersects(a,b){
 let [u,v,w,t]=a,[i,j,k,l]=b;
 return hit(u,v,w,i,j,k)||hit(u,v,w,j,l,k)||hit(v,t,w,i,j,k)||hit(v,t,w,j,l,k)
}
function validate(parts,b){
 let bands=[],blocked=0;
 for(let h=0;h<6;h++){
 let q=parts[h],centers=q.map(ring=>mul(ring.reduce(add,zero),.05)),f=ref[h];
 for(let j=0;j<q.length-1;j++){
 let a=q[j],l=q[j+1],bounds=box(),faces=[],boxes=[];
 for(let i=0;i<20;i++){
 let t=(i+1)%20,u=a[i],v=a[t],w=l[i],z=l[t],bb=box();
 extend(bounds,u);extend(bounds,w);extend(bb,u);extend(bb,v);extend(bb,w);extend(bb,z);
 boxes.push(bb);faces.push([u,v,w,z]);
 let r=dist(u,w)/dist(f[j][i],f[j+1][i]),s=dist(u,v)/dist(f[j][i],f[j][t]),e=dist(w,z)/dist(f[j+1][i],f[j+1][t]);
 if(!(Math.min(r,s,e)>=.25&&Math.max(r,s,e)<=1.65**2&&
 dot(cross(sub(v,u),sub(w,u)),sub(u,centers[j]))>0&&dot(cross(sub(z,w),sub(z,v)),sub(z,centers[j+1]))>0))
 blocked|=pb[h]|(h<2?12:0)
 }
 bands.push({h,j,bounds,faces,boxes});
 for(let g of targets[h])for(let [v,radius] of b[g]){
 let r=radius+.45;
 if(v[0]+r<bounds[0]||v[0]-r>bounds[3]||v[1]+r<bounds[1]||v[1]-r>bounds[4]||v[2]+r<bounds[2]||v[2]-r>bounds[5])continue;
 for(let w=0;w<20;w++)if(dist(a[w],v)<r*r||dist(l[w],v)<r*r){blocked|=pb[h]|bits[g];break}
 }
 }}
 if(blocked)return blocked;
 for(let i=0;i<bands.length;i++)for(let j=i;j<bands.length;j++){
 let a=bands[i],b=bands[j];if(apart(a.bounds,b.bounds))continue;
 if(a.h===0&&(b.h===1&&a.j===18&&b.j===0||(b.h===2||b.h===4)&&a.j<9&&b.j<5))continue;
 if(a.h===1&&(b.h===3||b.h===5)&&b.j<5)continue;
 check:for(let u=0;u<20;u++){
 if(apart(a.boxes[u],b.bounds))continue;
 for(let v=i===j?u+1:0;v<20;v++){
 if(!apart(a.boxes[u],b.boxes[v])&&intersects(a.faces[u],b.faces[v])){
 blocked|=pb[a.h]|pb[b.h];break check}
 }}
 }
 return blocked
}
function evaluate(q,last){
 let {p,r}=fk(q),{b,blocked}=body(p,r);
 if(blocked)return {blocked};
 let {parts,lift}=cloth(p,r,q,last);
 return {p,r,parts,lift,q,blocked:validate(parts,b)}
}
let state=evaluate(new Float64Array(axes.length)),velocity=new Float64Array(axes.length);
if(state.blocked)throw Error('neutral '+state.blocked);
const target=velocity.slice(),held=new Int32Array(9);
let warning=0,phase=0;
function set(k,angles){
 if(!nodes[k]||!Array.isArray(angles)||angles.length!==nodes[k].axes.length||!angles.every(Number.isFinite))throw Error('Invalid angles '+k);
 angles.forEach((a,j)=>{let i=offsets[k]+j;target[i]=clamp(a,axes[i].min,axes[i].max)})
}
// Coordinate both arms for the crossing gesture. The continuous weight
// fades to zero as either elbow opens or the shoulders move apart.
function goals(){
 let goal=target.slice(),a=offsets['Shoulder.R'],b=offsets['Shoulder.L'];
 let strength=clamp((Math.min(-target[a],-target[b])-9)/7,0,1)*clamp((Math.min(target[a+3],target[b+3])-65)/30,0,1)
   *clamp((Math.min(target[a+1],target[b+1])-9)/8,0,1);
 phase+=clamp(strength-phase,-.010,.010);
 if(phase>0){
 let t=phase*phase*(3-2*phase);
 for(let [j,aim] of [[a,[20.51,2.04,-12.81,54.19,51.04,84.94,27.13,-20.73,5.77]],[b,[19.79,1.44,-.52,47.67,67.46,118.54,30.19,-33.61,2.26]]]){
 for(let l=0;l<9;l++){
 let i=j-2+l,k=aim[l]*t;
 if(l===2)k*=t*t;
 if(l===3)k*=1+.6*(1-t);
 let blend=strength>.99||strength===0?1:clamp(phase*4,0,1);
 goal[i]=target[i]*(1-blend)+k*blend;
 }
 }}
 return goal
}
function tick(){
 let previousLift=state.lift,q=state.q,d=new Float64Array(q.length),mask=0;
 for(let i=0;i<axes.length;i++){
 if(!Number.isFinite(target[i]))throw Error('Non-finite input');
 target[i]=clamp(target[i],axes[i].min,axes[i].max)}
 let goal=goals();
 if(!phase&&!warning&&goal.every((v,i)=>v===q[i]&&!velocity[i])&&state.settled)return state;
 let cap=goal.reduce((n,v,i)=>n+(Math.abs(v-q[i])>3),0)>24? .86:2.2;
 const fingerSpan=[16,32].map(bit=>goal.reduce((v,a,i)=>axes[i].bit===bit?Math.max(v,Math.abs(a-q[i])):v,0));
 for(let i=0;i<held.length;i++)if(held[i]>0){mask|=1<<i;held[i]--}
 for(let i=0;i<q.length;i++){
 let err=goal[i]-q[i],v=velocity[i],a=axes[i];
 let span=a.bit===16?fingerSpan[0]:a.bit===32?fingerSpan[1]:0;
 let ratio=span>.01?Math.abs(err)/span:1;
 let speed=clamp(.18*err,-cap*ratio,cap*ratio);
 let limit=span>.01?Math.max(.02,.31*ratio):.31;
 let delta=clamp(speed-v,-limit,limit);
 d[i]=clamp(q[i]+v+delta,a.min,a.max)-q[i];
 if(Math.abs(err)<.003&&Math.abs(v)<.01)d[i]=err;
 if(a.bit&mask)d[i]=0
 }
 // Brake near obstacles before attempting the actual bounded update.
 let prediction=q.map((v,i)=>clamp(v+4*d[i],axes[i].min,axes[i].max));
 let risk=evaluate(prediction,state.lift).blocked;
 if(risk)for(let i=0;i<q.length;i++)if(axes[i].bit&risk){
 let limit=Math.max(.095,Math.abs(velocity[i])-.36);
 d[i]=clamp(d[i],-limit,limit)}
 let limited=0;
 for(let attempt=0;attempt<4;attempt++){
 let next=q.map((v,i)=>v+(axes[i].bit&mask?0:d[i]));
 let out=evaluate(next,state.lift);
 if(!out.blocked){
 let mid=evaluate(q.map((v,i)=>(v+next[i])*.5),state.lift);
 if(!mid.blocked){state=out;break}
 out=mid
 }
 let bits=out.blocked;
 if((bits&~mask)===0)break;
 if(bits&~limited){
 // Prefer withdrawing the inward components while preserving other axes.
 for(let i=0;i<d.length;i++)if(axes[i].bit&bits){
 let inward=axes[i].label==='外転'&&d[i]<0;
 d[i]=inward?0:axes[i].label==="外転"&&q[i]<0&&d[i]>0?d[i]:d[i]*.12}
 limited|=bits;
 }else if(attempt===1){
 // Move only the transverse joint out of the obstruction, then retry.
 for(let i=0;i<d.length;i++)if(axes[i].bit&bits){
 let a=axes[i];
 d[i]=a.label==='外転'&&q[i]<0&&goal[i]>q[i]?Math.min(.58,goal[i]-q[i]):a.label==='開閉'&&Math.abs(goal[i])<Math.abs(q[i])?clamp(goal[i]-q[i],-.4,.4):0
 }
 }else{
 mask|=bits;
 for(let j=0;j<held.length;j++)if(bits&(1<<j))held[j]=2
 }
 }
 if(state.lift.every((v,i)=>Math.abs(v-previousLift[i])<1e-6))state.settled=true;
 velocity=state.q.map((a,i)=>a-q[i]);
 warning=mask|limited|risk|(phase>0?3:0);
 return state
}
return {axes,keys,parents,offsets,target,set,tick,evaluate,get phase(){return phase},get current(){return state},get warning(){return warning}}
}
if(typeof module!=='undefined')module.exports=createKoyomi;
