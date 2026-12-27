const fs=require("fs")
function read(name){let [h,...a]=fs.readFileSync(name+".csv","utf8").trim().split(/\r?\n/);h=h.split(',');return a.map(r=>Object.fromEntries(r.split(',').map((v,i)=>[h[i],Number(v)])))}
let a=read('audit').filter((r,i)=>i%5===4), d=read('detail').filter(r=>r.window===-1)
if(a.length!==194||d.length!==194)throw Error('frames')
let out=['frame,time,offset,hair38,hair39,edge38,edge39,slots38,slots39,diag38,diag39,clear38,clear39,skin38,skin39,step38,step39']
for(let i=0;i<97;i++){
 let [u,v]=a.slice(2*i,2*i+2),[x,y]=d.slice(2*i,2*i+2)
 if(u.frame!==i||x.frame!==i||v.rev!==39||y.rev!==39)throw Error(i)
 out.push([i,u.time,u.offset,...['hairXor','edge','slotsXor'].flatMap(k=>[u[k],v[k]]),x.diagXor.toFixed(3),y.diagXor.toFixed(3),u.clearInside,v.clearInside,u.skinXor,v.skinXor,x.stepRGB.toFixed(4),y.stepRGB.toFixed(4)].join(','))
}
fs.writeFileSync('timeline.csv',out.join('\n')+'\n')
for(let t of [14,15,16,17,19,20,21,23,72,78]){
 let section=d.filter(r=>Math.abs(r.frame-t)<=7)
 console.log(out[t+1],...[38,39].map(rev=>Math.max(...section.filter(r=>r.rev===rev).map(r=>r.stepRGB)).toFixed(4)))
}
let o=read("openings")
console.log('sum',...['newClear','filledClear','matchingGaps','lostGaps','matchingSkin','lostSkin','noGapWithin1px'].map(k=>o.reduce((s,r)=>s+r[k],0)))
