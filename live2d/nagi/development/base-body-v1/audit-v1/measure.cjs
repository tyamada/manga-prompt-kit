const fs=require('fs'),z=require('zlib'),{plans,views}=require('../motion-v1/draw.cjs'),assert=require('assert')
const root='../../fullbody-rebuild-v1/skeleton/',bones=require(root+'common-v6/skeleton.json').poses[0].nodes
const joints=fs.readFileSync('../front-points.csv','utf8').trim().split(/\r?\n/).slice(1).map(r=>r.split(','))
const {round,cos,sin,min,max,abs,hypot,PI}=Math
const fmt=v=>typeof v==='number'?+v.toFixed(6):v,rows={}
function log(n,h,a){(rows[n]??=[h]).push(a.map(fmt).join(','))}
function png(path){
 const b=fs.readFileSync(path),w=b.readUInt32BE(16),h=b.readUInt32BE(20),chunks=[]
 for(let k=8;k<b.length;){let l=b.readUInt32BE(k);if(b.toString('ascii',k+4,k+8)==='IDAT')chunks.push(b.subarray(k+8,k+8+l));k+=12+l}
 const im=z.inflateSync(Buffer.concat(chunks)),stride=4*w+1
 const mask=new Uint8Array(N),col=new Uint8Array(N)
 for(let y=0;y<h;y++){
 let f=im[y*stride]
 if(!f)continue
 for(let x=0;x<w*4;x++){
 let k=y*stride+1+x,a=x>=4?im[k-4]:0,c=y?im[k-stride]:0,d=x>=4&&y?im[k-stride-4]:0,pa=abs(c-d),pb=abs(a-d),pc=abs(a+c-2*d)
 im[k]+=f===1?a:f===2?c:f===3?(a+c)>>1:pa<=pb&&pa<=pc?a:pb<=pc?c:d
 }}
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){
 let k=Math.floor((y+.5)*h/H)*stride+Math.floor((x+.5)*w/W)*4+1,i=y*W+x
 if(im[k+3]<128)continue
 mask[i]=1
 let r=im[k],g=im[k+1],b=im[k+2]
 col[i]=b-r>42&&b-g>26&&g>r?9:r-g>66&&g-b<43?21:g-r>27&&b-r>15?(g>155?7:6):b-g>19&&b-r>=9&&r>=g?(g>132?19:18):r>b+17&&r>120?3:g>140?1:2
 }
 return {mask,col}
}
const W=640,H=1024,N=W*H,K=930/169
const dist=(a,b)=>hypot(...a.map((v,i)=>v-b[i]))
function components(mask){
 let vis=mask.slice(),q=new Int32Array(N),ar=[]
 for(let i=0;i<N;i++)if(vis[i]){
 let a=0,b=1;q[0]=i;vis[i]=0
 while(a<b){let k=q[a++];for(let j of [k-1,k+1,k-W,k+W,k-W-1,k-W+1,k+W-1,k+W+1])if(vis[j]){vis[j]=0;q[b++]=j}}
 ar.push(b)
 }
 return ar.sort((a,b)=>b-a)
}
const proj=(p,v)=>[320+K*(-p[0]*cos(v*PI/4)+p[2]*sin(v*PI/4)),981-K*p[1]]
const handTag=(key)=>{let n=key.split('.')[0],b=key.endsWith('.R')?6:18
 if(n==='wrist'||n==='palm')return [b+5,key.endsWith('.R')?4:5]
 for(let [i,k] of ['thumb','index','middle','ring','little'].entries())if(n.startsWith(k))return [b+6+i]
 return ({shoulder:[b+3,1],elbow:[b+4,key.endsWith('.R')?4:5],hip:[2,b],knee:[b,b+1],ankle:[b+1,b+2],foot:[b+2],toe:[b+2],pronation:[key.endsWith('.R')?4:5],head:[30],jaw:[30],chin:[30],chest:[1],pelvis:[2],lumbar:[1,2],neck:[3,1],clavicle:[1],girdle:[1,b+3]})[n]||[b+2]}
const data={},masks={},stats={}
for(let [id,[ver,name,frames]] of Object.entries({idle:['wave-v5','待機',[0]],...plans})){
 let m=require(root+ver+'/motion.json'),p=m.positions
 if(id!=='idle')for(let k in bones){
 let {parent,cm}=bones[k];if(!parent)continue
 const ref=dist(cm,bones[parent].cm),length=p[k].map((v,i)=>dist(v,p[parent][i])),delta=length.map(x=>abs(x-ref))
 let steps=p[k].slice(1).map((v,i)=>dist(v,p[k][i])*K)
 log('bones','motion,parent,joint,refCm,minCm,maxCm,maxErrorCm,worstF,maxStepPx,toF',[id,parent,k,ref,min(...length),max(...length),max(...delta),delta.indexOf(max(...delta)),max(...steps),steps.indexOf(max(...steps))+1])
 }
 for(let f of frames)for(let v=0;v<8;v++){
 let key=[id,f,views[v]],raw=z.inflateSync(fs.readFileSync(process.env.NAGI_AUDIT+'/'+id+f+'_'+v)),surf=raw.subarray(0,N),bits=new Uint32Array(raw.buffer,raw.byteOffset+N,N)
 const path=id==='idle'?(v?'../idle-v1/'+views[v]+'.png':'../front-v1/idle.png'):'../motion-v1/'+id+'/'+id+'-'+String(f).padStart(3,'0')+'-'+views[v]+'.png'
 const {mask,col}=png(path),idle=id==='idle'
 masks[key]=mask
 const q=Object.fromEntries(joints.map(([k])=>[k,proj(p[k][f],v)]))
 let fail=0,off=0,vis=0
 for(let [k,par,,,kind,r] of joints){
 let [x,y]=q[k],tags=handTag(k),own=false,visible=false,near=99,counts=0,occ=0,rad=+r||2
 for(let j=round(y)-max(8,rad);j<=round(y)+max(8,rad);j++)for(let i=round(x)-max(8,rad);i<=round(x)+max(8,rad);i++){
 let ix=j*W+i,d=hypot(x-i,y-j)
 if(d<=rad){counts++;occ+=mask[ix]||0}
 if(mask[ix])near=min(near,d)
 if(d<=2.5){if(tags.some(t=>bits[ix]&(1<<t)))own=true;if(tags.includes(surf[ix]))visible=true}
 }
 if(near===99)for(let j=round(y)-50;j<=round(y)+50;j++)for(let i=round(x)-50;i<=round(x)+50;i++)if(mask[j*W+i])near=min(near,hypot(x-i,y-j))
 if(near>2.5)off++
 if(!own)fail++
 if(visible)vis++
 log('points','motion,frame,view,id,x,y,nearPx,fillRatio,ownAt2_5,visibleAt2_5',[...key,k,x,y,near,occ/counts,idle?'':+own,idle?'':+visible])
 }
 let ar=components(mask),top=Math.floor(mask.indexOf(1)/W),floor=Math.floor(mask.lastIndexOf(1)/W)
 let head=0,base=0,count=0,union=0,inter=0,wrong=0,tot=0
 let areas=Array.from({length:32},()=>[0,0,W,H,0,0,0,0])
 let feet=[0,0,W,H,0,0],areasByColor=Array(32).fill(0),sumX=Array(32).fill(0)
 for(let i=0;i<N;i++){
 let a=surf[i],y=i>>0;y=Math.floor(y/W);let x=i%W
 if(mask[i]){count++;areasByColor[col[i]]++;sumX[col[i]]+=x}
 if(a||mask[i])union++
 if(a&&mask[i])inter++
 if(a===30||a===81||a===31)head=max(head,y)
 if(mask[i]&&y>912&&col[i]===3){feet[0]++;feet[2]=min(feet[2],x);feet[3]=min(feet[3],y);feet[4]=max(feet[4],x);feet[5]=max(feet[5],y)}
 if(bits[i]){
 let u=bits[i];while(u){let t=31-Math.clz32(u&-u);areas[t][0]++;u&=u-1}
 }
 if(a){
 const b=areas[a];b[1]++;b[2]=min(b[2],x);b[3]=min(b[3],y);b[4]=max(b[4],x);b[5]=max(b[5],y)
 if([6,7,9,18,19,21].includes(a)&&[6,7,9,18,19,21].includes(col[i])){tot++;if((a<18)!==(col[i]<18))wrong++}
 }
 }
 const jointExtra=()=>{
 let h1=H,h2=0
 const hist=Array.from({length:32},()=>Array(32).fill(0)),cl=[],fills=[]
 for(let ix=0;ix<N;ix++){
 if(bits[ix]&(1<<30)){h1=min(h1,Math.floor(ix/W));h2=max(h2,Math.floor(ix/W))}
 if(surf[ix])hist[surf[ix]][col[ix]]++
 }
 for(let b of [6,18]){
 let side=b===6?'R':'L',arm=b===6?4:5
 for(let [k,A,B] of [['shoulder',1,b+3],['elbow',b+4,arm],['wrist',arm,b+5],['hip',2,b],['knee',b,b+1],['ankle',b+1,b+2],['thumbCMC',b+5,b+6],['indexMCP',b+5,b+7],['middleMCP',b+5,b+8],['ringMCP',b+5,b+9],['littleMCP',b+5,b+10]]){
 let name=k+'.'+side,[x,y]=q[name],n=0,d=99,lim=k==='hip'?40:24
 for(let j=round(y)-lim;j<=round(y)+lim;j++)for(let i=round(x)-lim;i<=round(x)+lim;i++){
 const bitsHere=bits[j*W+i];if(bitsHere&(1<<A)&&bitsHere&(1<<B)){n++;d=min(d,hypot(x-i,y-j))}
 }
 if(!idle)log('joins','motion,frame,view,joint,overlapPx,nearOverlapPx',[...key,name,n,n?d:''])
 }
 for(let tag of [b,b+1,b+3]){
 let r=hist[tag],right=r[6]+r[7]+r[9],left=r[18]+r[19]+r[21]
 log('palette','motion,frame,view,part,visible,rightColors,leftColors,expectedFraction',[...key,tag,areas[tag][1],right,left,(right+left)?(b===6?right:left)/(right+left):''])
 }
 let count=0,x0=W,y0=H,x1=0,y1=0,c=0,visibleFingers=0,tipMin=1e3,tipMax=-1e3
 for(let j=b+6;j<=b+10;j++)visibleFingers+=+(areas[j][1]>=8)
 const [x,y]=q['palm.'+side]
 for(let j=max(0,round(y)-93);j<=min(H-1,round(y)+93);j++)for(let i=max(0,round(x)-93);i<=min(W-1,round(x)+93);i++){
 let ix=j*W+i,tag=surf[ix]
 if((bits[ix]>>>(b+5))&63){count++;x0=min(i,x0);y0=min(j,y0);x1=max(i,x1);y1=max(j,y1);if(tag>=b+5&&tag<=b+10)c++}
 }
 let tag=b+2
 if(!idle)log('extremities','motion,frame,view,side,handW,handH,handPx,handVisiblePx,fingersOver8px,footPx,footVisiblePx,visibleFootW,visibleFootH',[...key,side,x1-x0+1,y1-y0+1,count,c,visibleFingers,areas[tag][0],areas[tag][1],areas[tag][1]?areas[tag][4]-areas[tag][2]+1:0,areas[tag][1]?areas[tag][5]-areas[tag][3]+1:0])
 }
 return h2
}
let fullHead=jointExtra()
 if(idle){
 for(let part of ['ankle.R','ankle.L','palm.R','palm.L','chin','shoulder.R','shoulder.L','pelvis']){
 let [u,vv]=q[part],hw=part==='chin'?76:part==='pelvis'?85:part.startsWith('ankle')?74:39
 let h0=part==='chin'?158:part==='pelvis'?70:part.startsWith('ankle')?10:39,h1=part==='chin'?6:part.startsWith('ankle')?82:part==='pelvis'?79:65
 let U=0,A=0,B=0,AB=0
 for(let y=round(vv)-h0;y<=round(vv)+h1;y++)for(let x=round(u)-hw;x<=round(u)+hw;x++){
 let ix=y*W+x;let a=mask[ix];let b=surf[ix]>0;A+=a;B+=+b;U+=+(a||b);AB+=+(a&&b)
 }
 log('idleZones','view,window,artPx,projectionPx,maskIoU',[key[2],part,A,B,AB/U])
 }
 }
 let bottom=fullHead
 if(idle){
 let widths=[]
 for(let y=170;y<=220;y++){let w=0;for(let x=100;x<540;x++)w+=mask[W*y+x];widths.push(w)}
 let neck=min(...widths.slice(28));bottom=[202,202,198,191,189,194,201,200][v]
 }
 for(let t of [6,7,9,18,19,21])log('colors','motion,frame,view,classId,px,meanX',[...key,t,areasByColor[t],areasByColor[t]?sumX[t]/areasByColor[t]:''])
 if(!idle)for(let t=1;t<32;t++){
 let [all,n,x,y,r,b]=areas[t];if(!all)continue
 log('parts','motion,frame,view,part,totalPx,visiblePx,width,height,visibleRatio',[...key,t,all,n,n?r-x+1:0,n?b-y+1:0,n/all])
 }
 let h=floor-top+1,hh=bottom-top+1
 log('images','motion,frame,view,top,bottom,headBase,bodyHeight,headHeight,ratio,pixels,islands,largestExtraPx,outside,ownMissing,visible,projectedIoU,footWidth,footHeight,colorOpposite,colorCount',[...key,top,floor,bottom,h,hh,h/hh,count,ar.length-1,ar[1]||0,off,idle?'':fail,idle?'':vis,inter/union,feet[4]-feet[2]+1,feet[5]-feet[3]+1,wrong,tot])
 }
 if(id==='idle')continue
 const endpoints=[0,...frames,m.frames-1]
 for(let i=1;i<endpoints.length;i++){
 let a=endpoints[i-1],b=endpoints[i]
 for(let v=0;v<8;v++){
 let before=masks[a===0?['idle',0,views[v]]:[id,a,views[v]]],after=masks[b===m.frames-1?['idle',0,views[v]]:[id,b,views[v]]]
 let inter=0,union=0
 for(let ix=0;ix<N;ix++){inter+=before[ix]&after[ix];union+=before[ix]|after[ix]}
 let peak=0,joint='',where=0,acc=0,ak='',at=0,drift=0
 for(let [k] of joints){
 let prev
 for(let t=a+1;t<=b;t++){
 let A=proj(p[k][t-1],v),B=proj(p[k][t],v),d=dist(A,B)
 if(d>peak){peak=d;joint=k;where=t}
 let step=B.map((val,n)=>val-A[n])
 if(t>=2){let op=proj(p[k][t-2],v),dd=dist(step,A.map((val,n)=>val-op[n]));if(dd>acc){acc=dd;ak=k;at=t}}
 if(/Floor/.test(k))drift=max(drift,dist(B,proj(p[k][0],v)))
 }}
 log('intervals','motion,from,to,view,frames,maskIoU,peakStepPx,joint,toF,peakSecondDiffPx,secondJoint,secondF,floorDriftPx',[id,a,b,views[v],b-a,inter/union,peak,joint,where,acc,ak,at,drift])
 }}
}
for(let k in rows){fs.writeFileSync(k+'.csv',rows[k].join('\n')+'\n');console.log(k,rows[k].length-1)}
