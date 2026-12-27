const fs=require("fs")
function read(name){let [h,...a]=fs.readFileSync(name+".csv","utf8").trim().split(/\r?\n/);h=h.split(',');return a.map(r=>Object.fromEntries(r.split(',').map((v,i)=>[h[i],Number(v)])))}
let a=read('audit').filter((r,i)=>i%5===4), d=read('detail').filter(r=>r.window===-1)
if(a.length!==194||d.length!==194)throw Error('frames')
let out=['frame,time,offset,hair35,hair36,edge35,edge36,slots35,slots36,diag35,diag36,clear35,clear36,skin35,skin36,step35,step36']
for(let i=0;i<97;i++){
 let [u,v]=a.slice(2*i,2*i+2),[x,y]=d.slice(2*i,2*i+2)
 if(u.frame!==i||x.frame!==i||v.rev!==36||y.rev!==36)throw Error(i)
 out.push([i,u.time,u.offset,...['hairXor','edge','slotsXor'].flatMap(k=>[u[k],v[k]]),x.diagXor.toFixed(3),y.diagXor.toFixed(3),u.clearInside,v.clearInside,u.skinXor,v.skinXor,x.stepRGB.toFixed(4),y.stepRGB.toFixed(4)].join(','))
}
fs.writeFileSync('timeline.csv',out.join('\n')+'\n')
for(let t of [64,17,35,50]){
 let section=d.filter(r=>Math.abs(r.frame-t)<=7)
 console.log(out[t+1],...[35,36].map(rev=>Math.max(...section.filter(r=>r.rev===rev).map(r=>r.stepRGB)).toFixed(4)))
}
let o=read("openings")
console.log('sum',...['newClear','filledClear','matchingGaps','lostGaps','matchingSkin','lostSkin','noGapWithin1px'].map(k=>o.reduce((s,r)=>s+r[k],0)))
console.log('changes outside',o.filter(r=>[64,17,35,50].every(t=>Math.abs(r.frame-t)>=(t===64?7:t===50?5:6))&&r.changedPixels>0).length)
