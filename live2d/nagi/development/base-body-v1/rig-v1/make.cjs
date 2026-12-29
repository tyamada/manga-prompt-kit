const fs=require('fs'),{names,out}=require('../motion-v5/frames.json'),{j}=require('../skeleton-v5/skeleton.json')
const tmp=process.argv[2],write=(file,obj)=>fs.writeFileSync(file,JSON.stringify(obj)+'\n')
const idx=n=>names.indexOf(n),clean=n=>n.replace('.',''),unit=1442/169
const pack={},all=[],rows=[],links=[],wrap=a=>a-360*Math.round(a/360)
function width(n){
 for(let [r,w] of [[/^Hip/,7],[/^Knee/,7.4],[/^Ankle/,5.3],[/^(Elbow|Shoulder)/,4.6],[/^Wrist/,3.5],[/^Palm/,3.3],[/^Eye/,2.6],[/^Ear/,1.6],[/^Head/,5],[/^Neck/,4.4],[/^Crown/,10],[/^Chin/,8],[/^Ball\.|^Heel\./,3.2],[/^(Pelvis|Lumbar|Chest|Collar)/,13.8]])if(r.test(n))return w*unit
 return unit*.88
}
const at=(f,n)=>f.slice(11+idx(n)*3,14+idx(n)*3)
for(let [motion,frames]of Object.entries(out)){
 let last={}
 pack[motion]=frames.map((f,i)=>{
 const angles={Base:0},v={Blink:f[1],Mouth:f[0],Yaw:f[3],NoseUp:unit*(-9.52*f[7]-3.1*f[10]),LipsUp:unit*(-8.4*f[7]-(5.65+.48*f[0])*f[10]),Cup:0,Pad:0},depth=[]
 function ease(lo,a,b,hi){const x=Math.max(0,Math.min(1,(i-lo)/(a-lo),(hi-i)/(hi-b)));return x*x*(3-2*x)}
 if(motion==='wave')v.Cup=ease(31,40,53,63)
 if(motion==='explain')v.Pad=ease(17,24,26,33)
 for(let n of names){
 const [x,y,z]=at(f,n),parent=j[n].parent,id=clean(n)
 depth.push(y)
 if(!parent){v.X=592+x*unit;v.Y=1529-z*unit;continue}
 let [a,b,c]=at(f,parent)
 if(/^Ankle\./.test(n)){v["X"+id]=592+a*unit;v["Y"+id]=1529-c*unit}
 angles[n]=Math.atan2(c-z,x-a)*180/Math.PI
 v['L'+id]=Math.hypot(c-z,x-a)*unit
 }
 for(let n of names.slice(1)){

 if(/^(Index|Thumb)Base\.R/.test(n)){
 let [x,,z]=at(f,n),[a,,c]=at(f,j[n].parent),t=angles['Palm.R']*Math.PI/180
 v['L'+clean(n)]=unit*((x-a)*Math.cos(t)+(c-z)*Math.sin(t))
 v['V'+clean(n)]=unit*((c-z)*Math.cos(t)-(x-a)*Math.sin(t))
 angles[n]=angles['Palm.R']
 }
 let key='A'+clean(n),u=angles[n]-(/^Ankle\.|^Ball\.|^Heel\./.test(n)?0:angles[j[n].parent])
 v[key]=last[key]===undefined?wrap(u):last[key]+wrap(u-last[key])

 last[key]=v[key]
 }
 for(let side of ['R','L']){
 const [x,,z]=at(f,'Eye.'+side),[a,,c]=at(f,'Head'),t=angles.Head*Math.PI/180
 v['EyeUp'+side]=unit*((x-a)*Math.cos(t)+(c-z)*Math.sin(t))
 v['EyeSide'+side]=unit*((c-z)*Math.cos(t)-(x-a)*Math.sin(t))
 }
 for(let name of ["Nose","Lips"]){
 let t=angles.Head*Math.PI/180,x=(name==="Nose"?81.23:71.67)*v.Yaw,y=-v[name+"Up"]
 v[name+"Up"]=x*Math.cos(t)+y*Math.sin(t)
 v[name+"Side"]=y*Math.cos(t)-x*Math.sin(t)
 }
 delete v.Yaw
 all.push(v);rows.push({depth});return v
 })
}
let params=[],lines=[]
for(let k of Object.keys(all[0])){
 let vals=all.map(v=>v[k]),min=Math.min(...vals),max=Math.max(...vals),base=vals[0]
 if(max-min<.0001)continue
 let id='Param'+k
 let scale=Math.max(max-base,base-min)
 params.push({k,id,min,max,base,scale});lines.push(['P',k,(min-base)/scale,(max-base)/scale,0,base,scale].join(' '))
}
let ordered=[]
function visit(n){if(ordered.includes(n))return;let p=j[n].parent;if(p)visit(p);ordered.push(n)}
names.forEach(visit)
 for(let side of ['R','L']){
 let [x,y,z]=at(out.wave[0],'Ankle.'+side)
 lines.push(['F','Foot'+side,592+x*unit,1529-z*unit].join(' '))
 }
for(let n of ordered){
 let id=clean(n),p=j[n].parent,parent=/^Ankle\./.test(n)?'-':/^Ball\.|^Heel\./.test(n)?'Foot'+n.at(-1):p?clean(p):'-',special=n==='Palm.R'?'Cup':n.endsWith('Tip.R')&&!n.startsWith('Toe')?'Pad':'-'
 lines.push(['B',id,parent,all[0]['A'+id]||0,all[0]['L'+id]||0,width(n),special].join(' '))
 links.push({name:n,parent:p,target:parent,rotation:'Rot'+id,warp:p?'Warp'+id:null,lengthCm:j[n].cm,angle:params.find(p=>p.k==='A'+id)?.id??null,span:params.find(p=>p.k==='L'+id)?.id??null,correction:special})
}
fs.mkdirSync('motions',{recursive:true})
for(let [name,seq] of Object.entries(pack)){
 let duration=(seq.length-1)/30,curves=[]
 for(let {id,k,base,scale}of params){
 if(seq.every(v=>Math.abs(v[k]-base)<1e-6))continue
 let s=[0,0]
 seq.slice(1).forEach((v,i)=>s.push(0,(i+1)/30,i===seq.length-2?0:(v[k]-base)/scale))
 if(Math.abs(seq.at(-1)[k]-base)>1e-5)throw Error(name+' '+k+' winding '+(s.at(-1)-base))
 curves.push({Target:'Parameter',Id:id,Segments:s})
 }
 let count=curves.length
 write('motions/'+name+'.motion3.json',{Version:3,Meta:{Duration:duration,Fps:30,Loop:false,AreBeziersRestricted:true,CurveCount:count,TotalSegmentCount:count*(seq.length-1),TotalPointCount:count*seq.length,UserDataCount:0,TotalUserDataSize:0,FadeInTime:0,FadeOutTime:0},Curves:curves})
 console.log(name,count)
}
write('rig.json',{unit,names,links,params})
write('depth.json',rows.map(r=>r.depth))
fs.writeFileSync(tmp+'/rig.txt',lines.join('\n')+'\n')
let input=[]
for(let [name,seq]of Object.entries(pack)){
 let curves=JSON.parse(fs.readFileSync('motions/'+name+'.motion3.json')).Curves
 seq.forEach((v,i)=>{let values=params.map(({id,base})=>curves.find(c=>c.Id===id)?.Segments[3*i+1]??0)
 input.push([name,i,...values].join(' '))})
}
fs.writeFileSync(tmp+'/input.txt',input.join('\n')+'\n')
console.log(params.length,ordered.length)
