const fs=require('fs'),path=require('path'),assert=require('assert')
const tmp=process.argv[2],src='../../bone/v1-auto/',rig='../../rigs/v1/Bone/'
const csv=p=>fs.readFileSync(p+'.csv','utf8').trim().split(/\r?\n/).slice(1).map(l=>l.split(',').map(s=>s!==''&&Number.isFinite(+s)?+s:s))
const frames=csv(src+'comparison'),native=csv(rig+'cubism'),valid=csv(src+'validation'),areas=csv(src+'areas')
const tracks=Array.from(frames,()=>({})),tables={},observed={},summary=[],anchors=[],all=[],profile=[]
for(const [t,id,a,x,y,x0,y0,x1,y1,tx,ty] of csv(path.join(tmp,'pixeltracks')))tracks[t][id]={a,x,y,x0,y0,x1,y1,tx,ty}
const out=(name,h,r)=>fs.writeFileSync(name+'.csv',h+'\n'+r.map(l=>l.map(v=>typeof v==='number'?+v.toFixed(4):v).join(',')).join('\n')+'\n')
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])
const minus=(a,b)=>[a[0]-b[0],a[1]-b[1]]
const groups=[...new Set(frames.map(r=>r[2]))]
for(const n of groups.slice(1)){
 const loc='../../skeleton/'+n+'/'
 tables[n]=require(loc+'motion.json').positions
 for(let r of csv(loc+'projection')){
  let [f,id,angle,j]=r,idx=n==='explain-v2'?8:6
  if(angle!==0||r[idx]==='')continue
  observed[[n,f,id,j]]=[r[idx],r[idx+1],r[idx===8?11:9]]
 }
}
function position(n,f,j){
 const [x,y]=tables[n==='idle'?'wave-v5':n][j][f]
 return [-930*x/169,930-930*y/169]
}
const stats=(v)=>{let a=[...v].sort((a,b)=>a-b);return a.length?[a.length,(a[a.length>>1]+a[(a.length-1)>>1])/2,a[Math.ceil(a.length*.95)-1],a.at(-1)]:[0,'','','']}
const metrics=['elbow.R','wrist.R','palm.R','thumbTip.R','middleTip.R','wrist.L','nose','mouth','chin','ear.L','ear.R','eye.R','eye.L','crown','knee.R','knee.L','shoulder.R','shoulder.L']
const points=[]
for(const row of frames){
 const [t,sec,n,f,local,id,off,match,mae,iou,step]=row
 assert(native[t][0]===t&&valid[t][0]===t&&valid[t][1]===0)
 let d=tracks[t],result={},pt={}
 function pick(j,k,mode='center'){
  let p=d[k];if(!p)return
  let q=mode==='tip'?[p.tx,p.ty]:mode==='crown'?[p.x0,p.y0]:[p.x,p.y]
  if(!pt[j]||pt[j].a<p.a)pt[j]={q,k,a:p.a}
 }
 for(let s of ['L','R']){
  for(let [j,k] of Object.entries({elbow:'Elbow',ear:'Ear',eye:'Iris',knee:'Knee',shoulder:'Shoulder'}))pick(j+'.'+s,k+'_'+s)
  pick('eye.'+s,'Swap_ClosedLid_'+s)
  pick('wrist.'+s,'Cuff_'+s,'tip')
  for(let prefix of ['Finger_','Swap_Palm_','Swap_Dorsal_']){
   pick('palm.'+s,(prefix==='Finger_'?'HandBack_':prefix+'Base_')+s)
   for(let finger of ['thumb','index','middle','ring','little'])pick(finger+'Tip.'+s,prefix+finger+(finger==='thumb'?'_IP_':'_DIP_')+s,'tip')
  }
 }
 pick('nose','Nose');pick('mouth','LipUpper');pick('mouth','Swap_MouthInside');pick('chin','Chin','tip');pick('crown','Hair_Crown_L','crown');pt.crown.q[0]=d.Hair_Crown_L.x0;pt.crown.q[1]=Math.min(d.Hair_Crown_L.y0,d.Hair_Crown_R.y0)
 for(const [j,{q,k,a}] of Object.entries(pt)){
  const b=position(n,f,j),obs=match==='exact'?observed[[n,f,id,j]]:null
  const move=minus(q,b),rel=minus(move,t===0?[...move]:points[0][j].move)
  const track=Math.hypot(...rel),ref=obs?dist(obs,b):'',end=obs?dist(obs,q):''
  result[j]={q,b,k,move,ref,track,end}
  anchors.push([t,n,f,id,j,k,a,...b,...q,obs?.[0]??'',obs?.[1]??'',obs?.[2]??'',ref,dist(b,q),track,end])
 }
 points.push(result)
 const max=Object.entries(result).filter(([j,x])=>x.ref!=='').sort((a,b)=>b[1].ref-a[1].ref)[0]
 const prev=t?points[t-1]:null
 const jumps=prev?Object.keys(result).map(j=>[j,dist(result[j].move,prev[j].move)]).sort((a,b)=>b[1]-a[1])[0]:['',0]
 all.push([t,n,f,id,off,mae,iou,step,native[t][4]*930/3718,valid[t][2]*930/3718,max?.[0]??'',max?.[1].ref??'',...jumps,...metrics.map(j=>result[j].track)])
}
out('anchors','total,motion,frame,art,joint,layer,opacity,boneX,boneY,meshX,meshY,artX,artY,method,boneArt,meshBone,relativeDrift,meshArt',anchors)
out('frames','total,motion,frame,art,offset,regionMAE,regionIoU,videoStep,rigWorst930,exportWorst930,maxObservedJoint,boneArtMax,largestDriftStepJoint,driftStep,'+metrics.join(','),all)
for(const n of groups){
 let rows=all.filter(x=>x[1]===n),r=anchors.filter(x=>x[1]===n)
 for(const j of Object.keys(points[0])){
  let data=r.filter(x=>x[4]===j)
  for(const [i,metric] of [[14,'boneArt'],[16,'relativeDrift'],[17,'meshArt']]){
   let set=data.filter(x=>x[i]!=='').sort((a,b)=>b[i]-a[i])
   summary.push([n,j,metric,...stats(set.map(x=>x[i])),set[0]?.[2]??'',set[0]?.[0]??''])
  }
 }
 const exact=rows.filter(x=>!x[4])
 let peak=exact.sort((a,b)=>b[5]-a[5])[0],jump=rows.slice().sort((a,b)=>b[13]-a[13])[0]
 console.log(n,'peak exact',peak[2],peak[5],'step',jump[2],jump[12],jump[13].toFixed(1))
 for(const j of new Set(areas.filter(x=>rows.some(y=>y[0]===x[0])).map(x=>x[3]))){
  const a=areas.filter(x=>x[3]===j&&frames[x[0]][2]===n&&x[2]===0&&x[8]!=='').sort((a,b)=>b[8]-a[8])
  profile.push([n,j,...stats(a.map(x=>x[8])),a[0]?.[0]??''])
 }
}
out('summary','motion,joint,metric,count,median,p95,max,frame,total',summary)
out('regions','motion,joint,exactCount,medianMAE,p95,max,total',profile)
assert(all.length===567&&tracks.every(x=>x.Nose))

const overlaps=[],outside=[]
for(const [t,sec,n,f] of frames){
 const d=tracks[t],b=points[t]
 const min=-256*3720/3718
 let visible=Object.entries(d).filter(([k,v])=>v.a>=.05&&v.x0<min).sort((a,b)=>a[1].x0-b[1].x0)
 if(visible.length)outside.push([t,n,f,visible[0][0],min-visible[0][1].x0,Math.max(0,...Object.keys(b).filter(k=>k.endsWith('Tip.R')).map(k=>min-b[k].b[0]))])
 for(let side of ['R','L'])for(let finger of ['thumb_IP','index_DIP','middle_DIP','ring_DIP','little_DIP']){
  const orig=d['Finger_'+finger+'_'+side]
  if(!orig||orig.a<=.05)continue
  for(let alt of ['Palm','Dorsal']){
   const swap=d['Swap_'+alt+'_'+finger+'_'+side]
   if(swap&&swap.a>.05)overlaps.push([t,n,f,side,finger,alt,orig.a,swap.a,dist([orig.tx,orig.ty],[swap.tx,swap.ty])])
  }
 }
}
out('overlap','total,motion,frame,side,digit,swap,originalOpacity,swapOpacity,tipSeparation',overlaps)
out('clipping','total,motion,frame,part,meshBeyondLeftEdge,boneBeyondLeftEdge',outside)
for(const n of groups){
 const a=overlaps.filter(x=>x[1]===n&&x[6]>=.25&&x[7]>=.25).sort((x,y)=>y[8]-x[8])
 if(a.length)console.log(a[0])
}
