const fs=require('fs'),{plans,views}=require('../motion-v1/draw.cjs'),root='../../fullbody-rebuild-v1/skeleton/'
const {abs,max,min,hypot,sin,cos,PI,round}=Math
const K=930/169,dist=(a,b)=>hypot(...a.map((x,i)=>x-b[i])),project=([x,y,z],i)=>[320+K*(-cos(i*PI/4)*x+sin(i*PI/4)*z),981-y*K]
let out=['view,digit,angleDeg,tipOffsetCm,tipOffsetPx,rawInPx,ifOnlyF47InPx,rawOutPx,ifOnlyF47OutPx']
const p=require(root+'wave-v5/motion.json').positions
for(let i=0;i<8;i++)for(let [idx,name] of ['thumb','index','middle','ring','little'].entries()){
 let base=p[name+(idx?'MCP':'CMC')+'.R'][47],tips=p[name+'Tip.R'],[x,y,z]=tips[47].map((v,j)=>v-base[j]),r=[.59,.12,0,-.06,-.15][idx]
 let q=[x*cos(r)-y*sin(r),x*sin(r)+y*cos(r),z].map((v,j)=>v+base[j])
 let [a,b,c,d]=[tips[46],tips[47],tips[48],q].map(x=>project(x,i))
 out.push([views[i],name,...[r*180/PI,dist(q,tips[47]),dist(b,d),dist(a,b),dist(a,d),dist(b,c),dist(d,c)].map(x=>x.toFixed(4))].join(','))
}
fs.writeFileSync('finger.csv',out.join('\n')+'\n')
function read(name){
 const [h,...r]=fs.readFileSync(name+'.csv','utf8').trim().split(/\r?\n/)
 return r.map(row=>Object.fromEntries(row.split(',').map((x,i)=>[h.split(',')[i],x===''?null:isNaN(+x)?x:+x])))
}
const images=read('images'),points=read('points'),parts=read('extremities'),joins=read('joins'),trans=read('intervals'),palette=read('palette')
let sheets=[],result=['motion,frame,seconds,ratioMin,ratioMax,topRange,bottomRange,outside,hiddenHands,hiddenFeet,minOverlap,peakIncomingPx,peakToF,peakJoint']
for(const [id,[ver,n,frames]] of Object.entries({idle:['','待機',[0]],...plans})){
 for(let f of frames){
 const sel=x=>x.motion==id&&x.frame==f,rows=images.filter(sel),ex=parts.filter(sel),js=joins.filter(sel),prev=trans.filter(x=>x.motion===id&&x.to===f).sort((a,b)=>b.peakStepPx-a.peakStepPx)[0]
 const range=k=>max(...rows.map(x=>x[k]))-min(...rows.map(x=>x[k]))
 const summary=[id,f,(f/30).toFixed(3),min(...rows.map(x=>x.ratio)),max(...rows.map(x=>x.ratio)),range('top'),range('bottom'),rows.reduce((a,v)=>a+v.outside,0),ex.filter(x=>!x.handVisiblePx).length,ex.filter(x=>!x.footVisiblePx).length,js.length?min(...js.map(x=>x.overlapPx)):'',prev?.peakStepPx,prev?.toF,prev?.joint]
 result.push(summary.join(','))
 sheets.push({n,id,f,summary,rows:rows.map(x=>({...x,pts:points.filter(v=>sel(v)&&v.view===x.view).map(v=>[v.id,v.x,v.y,v.nearPx,v.ownAt2_5,v.visibleAt2_5]),parts:ex.filter(v=>v.view===x.view)}))})
 }}
fs.writeFileSync('poses.csv',result.join('\n')+'\n')
fs.writeFileSync('audit.js','const poses='+JSON.stringify(sheets)+'\n')
for(let t of [0,1]){let r=palette.filter(a=>+(a.motion!=='idle')===t&&a.rightColors+a.leftColors>=120)
console.log('palette',t,r.length,min(...r.map(x=>x.expectedFraction)))}
for(let j of ['thumb','index','little'])console.log(read('finger').filter(a=>a.digit===j).sort((a,b)=>b.tipOffsetPx-a.tipOffsetPx)[0])
