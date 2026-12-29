// Orthographic cel drawings. All dimensions and joint samples are in centimetres.
const fs=require('fs'),z=require('zlib')
const {sin,cos,abs,max,min,hypot,PI,round,atan2,sqrt}=Math
const add=(a,b)=>a.map((v,i)=>v+b[i]),mul=(a,t)=>a.map(x=>x*t),sub=(a,b)=>add(a,mul(b,-1)),mix=(a,b,t)=>add(a,mul(sub(b,a),t)),unit=a=>mul(a,1/hypot(...a)),cross=([x,y,z],[a,b,c])=>[y*c-z*b,z*a-x*c,x*b-y*a],clamp=x=>min(1,max(0,x))
const X=[1,0,0],Y=[0,1,0],Z=[0,0,1]
const plans={
 wave:['wave-v5','あいさつ',[13,26,36,41,47,53,63,69]],
 explain:['explain-v2','説明',[17,25,32,36,37,45,56,64]],
 bow:['bow-v6','お礼',[16,28,40,56,64]],
 shift:['shift-v5','左右の重心移動',[15,28,50,68,85]],
 turn:['turn-v3','顔の左右往復',[12,23,24,36,48,60,72,84]],
 mouth:['mouth-v6','口の開閉',[9,13,20,28,36,45,48,53]]
}
const views=['front','right45','right90','right135','back','left135','left90','left45']
const W=640,H=1024,S=3,w=W*S,h=H*S,K=930/169*S
function png(file,rgba){
 function chunk(name,b){
 const a=Buffer.alloc(12+b.length);a.writeUInt32BE(b.length);a.write(name,4);b.copy(a,8);a.writeUInt32BE(z.crc32(a.subarray(4,-4)),a.length-4);return a}
 const hdr=Buffer.alloc(13);hdr.writeUInt32BE(W);hdr.writeUInt32BE(H,4);hdr[8]=8;hdr[9]=6
 fs.writeFileSync(file,Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',hdr),chunk('IDAT',z.deflateSync(rgba,{level:5})),chunk('IEND',Buffer.alloc(0))]))
}
const skin=0xffdbc5,shirt=0xdbe2ed,waist=0x60697f,ink=0x322937
function draw(id,f,view){
 const [ver]=plans[id],m=require('../../fullbody-rebuild-v1/skeleton/'+ver+'/motion.json'),pt=k=>m.positions[k][f]
 const a=view*PI/4,c=cos(a),s=sin(a)
 const project=([x,y,z])=>[w/2+K*(-c*x+s*z),981*S-K*y,s*x+c*z]
 const D=new Float32Array(w*h).fill(-999),C=new Uint32Array(w*h),I=new Int16Array(w*h)
 function tri(A,B,E,color,part){
 let [x,y]=A,u=B[0]-x,v=B[1]-y,p=E[0]-x,q=E[1]-y,det=u*q-v*p
 if(abs(det)<1e-7)return
 let l=max(0,Math.ceil(x+min(0,u,p))),r=min(w-1,Math.floor(x+max(0,u,p))),t=max(0,Math.ceil(y+min(0,v,q))),b=min(h-1,Math.floor(y+max(0,v,q)))
 for(let j=t;j<=b;j++)for(let i=l;i<=r;i++){
 let m=((i-x)*q-(j-y)*p)/det,n=((j-y)*u-(i-x)*v)/det,o=1-m-n
 if(m<-.00001||n<-.00001||o<-.00001)continue
 let d=A[2]*o+B[2]*m+E[2]*n,k=j*w+i
 if(d<D[k])continue
 let light=A[3]*o+B[3]*m+E[3]*n
 let col=typeof color==='number'?color:color(A[4]*o+B[4]*m+E[4]*n,A[5]*o+B[5]*m+E[5]*n)
 let shade=light<-.19?.77:light<.04?.87:.949+.064*light
 if(col===ink||part===99)shade=1
 let R=min(255,round((col>>16)*shade)),G=min(255,round(((col>>8)&255)*shade)),L=min(255,round((col&255)*shade+(1-shade)*24))
 C[k]=(R<<16)|(G<<8)|L;D[k]=d;I[k]=part
 }}
 // Smooth rings, each defined by a centre, a lateral and a sagittal radius.
 function loft(rows,color,part,axis=X,depth=Z,count=32,steps=3){
 let prev
 for(let g=0;g<=(rows.length-1)*steps;g++){
 let i=min(rows.length-2,Math.floor(g/steps)),t=g/steps-i
 let A=rows[max(0,i-1)],B=rows[i],E=rows[i+1],F=rows[min(i+2,rows.length-1)]
 let vals=B.map((b,j)=>{let a=A[j],e=E[j],f=F[j];return b+.5*t*(e-a+t*(2*a-5*b+4*e-f+t*(3*(b-e)+f-a)))})
 let [x,y,z,rx,rz,yy]=vals
 let ring=[]
 for(let j=0;j<=count;j++){
 let angle=j/count*PI*2-PI
 let point=add([x,y,z],add(mul(axis,sin(angle)*rx),mul(depth,cos(angle)*rz)))
 ring.push([...project(point),0,angle,yy??y])
 }
 if(prev){
 for(let j=0;j<=count;j++){
 let normal=unit(cross(sub(ring[(j+1)%count].slice(0,3),ring[(j+count-1)%count].slice(0,3)).map((v,k)=>k===2?v:v/K),sub(ring[j].slice(0,3),prev[j].slice(0,3)).map((v,k)=>k===2?v:v/K)))
 let light=(normal[2]<0?-1:1)*(-.45*normal[0]-.7*normal[1]+.56*normal[2])||0
 ring[j][3]=light;if(g===1)prev[j][3]=light
 }
 for(let j=0;j<count;j++){tri(prev[j],ring[j],prev[j+1],color,part);tri(ring[j],ring[j+1],prev[j+1],color,part)}
 }prev=ring
 }}
 function tube(A,B,profile,col,i,hint=Z,n=24){
 let dir=unit(sub(B,A));if(abs(dir.reduce((sum,x,k)=>sum+x*hint[k],0))>.96)hint=X
 let axis=unit(cross(dir,hint)),dep=unit(cross(axis,dir))
 loft(profile.map(([t,r,d])=>[...mix(A,B,t),r,d??r,t]),col,i,axis,dep,n,2)
 }
 function oval(P,x,y,z,col,i,axis=X,depth=Z,up=Y){
 loft(Array.from({length:11},(_,k)=>{let u=PI*k/10;return [...add(P,mul(up,y*cos(u))),x*sin(u),z*sin(u)]}),col,i,axis,depth,20,1)
 }
 const pelvis=pt('pelvis'),lum=pt('lumbar'),ch=pt('chest'),neck=pt('neck'),head=pt('head')
 const pitch=atan2(neck[2]-lum[2],neck[1]-lum[1]),dep=[0,-sin(pitch),cos(pitch)],up=[0,cos(pitch),sin(pitch)]
 const offset=(p,d)=>add(p,mul(dep,d))
 const body=(p,r,d,o=0)=>[...offset(p,o),r,d]
 const mid=mix(lum,ch,.5),sh=mix(pt('shoulder.R'),pt('shoulder.L'),.5)
 loft([body(neck,5.1,5.4),body(mix(neck,sh,.45),10.7,6.5),body(sh,15,8,1),body(mix(sh,ch,.64),13,9.1,1.5),body(ch,12,9.6,1.5),body(mid,10.5,7.7),body(lum,9.4,7.1),body(mix(lum,pelvis,.52),11.2,8.4),body(mix(lum,pelvis,.62),11.4,8.5),body(mix(lum,pelvis,.65),10.5,8),body(mix(lum,pelvis,.68),.02,.02)],(u,y)=>abs(y-(mix(lum,pelvis,.54)[1]-sin(pitch)*cos(u)*8))<.14?0x9096a9:shirt,1,X,dep,48)
 loft([[...mix(lum,pelvis,.18),8.75,6.5],[...pelvis,13,9],[...add(pelvis,[0,-5,-.8]),14.8,10.36],[...add(pelvis,[0,-10,-1]),14,9.7],[...add(pelvis,[0,-13,-.4]),10,7.6],[...add(pelvis,[0,-14,0]),2,3]],waist,2,X,Z,80,5)
 tube(mix(neck,ch,.12),head,[[0,3.3],[.18,3.5],[.54,3.45],[.86,3.3]],skin,3)
 oval(neck,5.9,1.2,5.75,0xa5aabb,1,X,dep,up)
 for(let side of ['R','L']){
 let right=side==='R',sg=right?1:-1,j=k=>pt(k+'.'+side),base=right?10:40
 let hip=j('hip'),knee=j('knee'),an=j('ankle'),toe=j('toe'),shoulder=j('shoulder'),el=j('elbow'),wr=j('wrist'),palm=j('palm')
 let thigh=right?0x21868c:0x9267b4,shin=right?0x70c5b1:0xb6a2d6
 tube(hip,knee,[[-.08,4], [.06,6.9,7.7],[.21,7.45,8.2],[.39,6.8,7.6],[.78,4.9,5.5],[.98,4.12,4.7],[1.04,3.95,4.1]],(u,v)=>v>.991?shin:thigh,base,Z,64)
 tube(knee,an,[[-.038,3.7,4.2],[.01,4.19,4.5],[.15,4.12,4.65],[.34,4.7,5.5],[.53,4.1,4.85],[.85,2.84,3.35],[.981,2.7,3.17],[.99,2.48]],shin,base+1)
 let x=an[0],z0=an[2]
 loft([[x,14,z0,2.42,2.8],[x,9,z0,2.7,3.4],[x,6,z0+1.6,3,5.6],[x,4,z0+4.2,3.5,8.35],[x,2,z0+5.85,3.88,8.35],[x,.4,z0+5.6,3.58,8.45],[x,0,z0+5,2,7]],skin,base+2)
 for(let k=0;k<5;k++)oval([x+sg*(k*1.44-2.88),1.55,toe[2]+.45-k*.42],1.04-k*.08,1.4-k*.1,2.75-k*.21,skin,base+2)
 let blue=right?0x4276bc:0xe16c51
 tube(shoulder,el,[[-.228,.12],[-.146,3.85],[.01,5.07],[.27,4.7],[.55,4.54],[.585,4.68],[.59,3.65]],(u,v)=>v>.525&&v<.542?0x534e68:blue,base+3)
 tube(shoulder,el,[[.415,3.85],[.67,3.42],[.95,2.84],[1.02,2.92],[1.12,.35]],skin,base+4)
 tube(el,wr,[[-.11,.15],[-.02,2.84],[.21,3.27],[.44,3.06],[.84,2.04],[1.04,1.88]],skin,base+4)
 let ax=unit(sub(j('littleMCP'),j('indexMCP'))),v=unit(sub(palm,wr)),norm=unit(cross(ax,v))
 let end=mix(j('middleMCP'),j('ringMCP'),.42)
 loft([[...mix(wr,palm,-.2),1.72,1.81],[...wr,1.92,1.76],[...mix(wr,end,.62),3.45,1.63],[...end,3.64,1.26],[...mix(end,j('middlePIP'),.36),2.2,.87]],skin,base+5,ax,norm,20)
 for(let [idx,name] of ['thumb','index','middle','ring','little'].entries()){
 const pts=(idx===0?['CMC','MCP','IP','Tip']:['MCP','PIP','DIP','Tip']).map(q=>[...j(name+q)])
 if(id==="wave"&&right&&f===47){
  const ang=[.59,.12,0,-.06,-.15][idx]
  for(let h=1;h<4;h++){
   const [x,y,z]=sub(pts[h],pts[0]);pts[h]=add(pts[0],[x*cos(ang)-y*sin(ang),x*sin(ang)+y*cos(ang),z])
  }
 }
 const r=[1.06,.86,.86,.8,.71][idx]
 for(let k=0;k<3;k++)tube(pts[k],pts[k+1],[[-.23,r*.68],[.02,r],[.83,r*.86],[1,r*.73],[1.12,.02]],skin,base+6+idx,Z,12)
 }
 }
 const dir=sub(pt('nose'),head),yaw=atan2(dir[0],dir[2]),tilt=atan2(-dir[1],hypot(dir[0],dir[2]))-.181
 const side=[cos(yaw),0,-sin(yaw)],front=[sin(yaw)*cos(tilt),-sin(tilt),cos(yaw)*cos(tilt)],vertical=cross(front,side)
 const at=(x,y,z)=>add(head,add(mul(side,x),add(mul(vertical,y),mul(front,z))))
 let blink=clamp((pt('upperLid.R')[1]-pt('lowerLid.R')[1])/.98),open=id==='mouth'?clamp((141.375-pt('chin')[1])/.415):0
 if(id==="bow"&&f>=28&&f<=56)blink=0
 function face(u,y){
 let x=abs(u)*9.8
 if(x>12)return skin
 if(y>-.9&&y<5.8){
 let t=(x-4.35)/3.1,rr=1-t*t
 if(abs(t)<1.07&&abs(y-(4.27+.16*t+.48*rr))<.09+.10*max(0,rr))return 0x543947
 let top=1.27+.13*t+(1.41*blink-.42)*rr,low=1.27+.13*t-(.38+1.09*blink)*rr
 if(!blink&&abs(t)<1.05&&abs(y-(1.31+.55*t*t))<.235)return ink
 if(!blink)return skin
 if(abs(t)<1.03&&y>top+.74&&y<top+.82)return 0xb87565
 if(t>-.94&&t<1.23&&abs(y-top)<.29+.08*t&&y>low-.18)return 0x271f33
 if(abs(t)<=1&&y>low&&y<top){
 let dx=x-4.28,dy=y-1.35,q=hypot(dx,dy*.93)
 if(hypot(dx-.52,dy-.52)<.29||hypot(dx+.59,dy+.67)<.13)return 0xffffff
 if(q<.57||q>1.22&&q<1.43)return 0x231c32
 if(q<=1.22)return dy>0?0x564b8c:0x9990e9
 return y>top-.57?0xbdb5c8:0xfffcff}
 if(abs(t)<.95&&abs(y-low)<.084)return 0x503141
 }
 if(x<.23&&y>-2.16&&y<-1.71)return 0xb4746b
 let k=x/(1.37+.49*open),v=y+4.82+.17*open-.033*k*k
 if(k<1&&abs(v)<.14+open*1.17*sqrt(1-k*k))return v<-.28?0xe8878b:0x713841
 if(k<.56&&abs(v+.47+open)<.071)return 0xe0a48d
 return skin
 }
 loft([[18.45,.005,.005,-.4],[18.13,2.75,2.8,-.4],[16.6,5.86,6.4,-.65],[13.6,8.38,9.1,-.8],[10,9.7,10.4,-.6],[6.2,9.8,10.7,-.3],[2.6,9.16,10.1,0],[.2,8.56,9.3,.41],[-2.6,7.44,8.42,1.42],[-5.37,5.6,6.95,2.4],[-7.2,3.17,4.31,4.4],[-8.35-open*.42,.74,1.56,6.25],[-8.45-open*.42,.01,.01,6.3]].map(([y,r,d,o])=>[...at(0,y,o),r,d,y]),face,80,side,front,112,5)
 for(let sg of [-1,1]){
 oval(at(9*sg,.45,0),1.55,2.85,1.39,skin,81,side,front,vertical)
 oval(at(9.74*sg,.54,.21),.91,1.95,1.24,0xe8a791,81,side,front,vertical)
 }
 loft([[.7,.34,.42,9.19],[-1.8,.64,.89,9.86],[-2.16,.52,.84,9.87],[-2.64,.54,.5,9.62]].map(([y,r,d,o])=>[...at(0,y,o),r,d]),skin,80,side,front,18,2)
 let out=Buffer.alloc(H*(1+W*4))
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){
 let r=0,g=0,b=0,num=0
 for(let j=0;j<S;j++)for(let l=0;l<S;l++){
 let k=(S*y+j)*w+x*S+l,d=D[k];if(d===-999)continue
 let col=C[k],edge=0
 for(let offset of [-2,2,-2*w,2*w]){
 let diff=d-D[k+offset]
 if(diff>1.75)edge=1
 else if(I[k]!=I[k+offset]&&diff>=0)edge=max(edge,.6)
 }
 if(edge>0)col=edge===1?ink:(((col&0xfefefe)>>>1)+((ink&0xfefefe)>>>1))
 num++;r+=col>>16;g+=col>>8&255;b+=col&255
 }
 if(!num)continue
 let k=y*(W*4+1)+1+x*4
 out[k]=round(r/num);out[k+1]=round(g/num);out[k+2]=round(b/num);out[k+3]=round(255*num/(S*S))
 }
 let base=id+'-'+String(f).padStart(3,'0')
 fs.mkdirSync(id,{recursive:true})
 png(id+'/'+base+'-'+views[view]+'.png',out)
}
if(require.main===module){let [, ,id,t,v]=process.argv;for(let f of t?[+t]:plans[id][2]){for(let n of v?[+v]:views.map((_,i)=>i))draw(id,f,n);console.log(id,f)}}
module.exports={plans,views}
