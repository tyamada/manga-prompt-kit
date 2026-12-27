const fs=require("fs"),assert=require("assert")
function csv(file){
 let [h,...r]=fs.readFileSync(file+".csv","utf8").trim().split(/\r?\n/)
 return r.map(line=>Object.fromEntries(line.split(",").map((v,i)=>[h.split(",")[i],v===""?null:isNaN(v)?v:+v])))
}
const f=csv("face"),keys=Object.keys(f[0]).filter(v=>v.startsWith("art")).map(x=>x.slice(3))
const exact=f.filter(v=>v.offset===0).map(v=>v.frame),movement=[[]],steps=[],intervals=[]
assert(f.length===97&&keys.length===14&&exact.length===35)
const round=v=>+v.toFixed(3)
for(let b=1;b<exact.length;b++){
 let l=exact[b-1],h=exact[b]
 for(let k of keys){
  let delta=(prefix,i,j)=>round(f[j][prefix+k]-f[i][prefix+k])
  let art=delta("art",l,h),x=delta("v25",l,h),y=delta("v26",l,h)
  intervals.push([l,h,k,art,x,y,round(Math.abs(x-art)),round(Math.abs(y-art))])
  for(let j=l+1;j<=h;j++){
   let a=delta("v25",j-1,j),c=delta("v26",j-1,j),s=round(art/(h-l))
   let row=[j-1,j,l,h,k,s,a,c,round(Math.abs(a-s)),round(Math.abs(c-s))]
   steps.push(row);(movement[j]??=[]).push([k,s,a,c])
  }
 }
}
function save(file,h,rows){fs.writeFileSync(file+".csv",[h,...rows.map(x=>x.join(","))].join("\n")+"\n")}
save("steps","from,to,artFrom,artTo,point,artMeanStep,v25,v26,err25,err26",steps)
save("intervals","from,to,point,art,v25,v26,err25,err26",intervals)
const mean=(rows,n)=>round(rows.reduce((p,r)=>p+Math.abs(r[n]),0)/rows.length)
const peak=(rows,n)=>rows.reduce((a,b)=>Math.abs(a[n])>=Math.abs(b[n])?a:b)
let stats=[]
for(let k of [...keys,"all"]){
 let a=steps.filter(v=>v[4]===k||k==="all"),b=intervals.filter(v=>v[2]===k||k==="all")
 stats.push([k,mean(a,8),mean(a,9),mean(b,6),mean(b,7),...([6,7].flatMap(n=>[peak(a,n)[1],peak(a,n)[n]]))])
}
save("step-summary","point,stepError25,stepError26,intervalError25,intervalError26,to25,maxStep25,to26,maxStep26",stats)
const ear=csv("ear-rim"),earInfo=[],rimStats=[]
assert(ear.length===582)
for(let i=0;i<=96;i++)earInfo.push(ear.slice(i*6,i*6+6))
for(let side of ["L","R"])for(let k of ["edgeX","centerY","width","height","ink","inkStep"]){
 let set=earInfo.map(rows=>rows.filter(r=>r.side===side)).filter(rows=>!rows[0].offset&&rows.every(r=>r[k]!=null))
 if(k==="inkStep"){
  let errs=[]
  for(let b=1;b<exact.length;b++){
   let [a,c]=[exact[b-1],exact[b]].map(i=>earInfo[i].filter(r=>r.side===side).map(r=>r.ink))
   if([...a,...c].includes(null))continue
   errs.push([1,2].map(z=>(c[z]-a[z])-(c[0]-a[0])))
  }
  rimStats.push([side,"inkInterval",errs.length,mean(errs,0),mean(errs,1)]);continue
 }
 let errs=set.map(rows=>[rows[1][k]-rows[0][k],rows[2][k]-rows[0][k]])
 rimStats.push([side,k,set.length,mean(errs,0),mean(errs,1)])
}
save("ear-summary","side,metric,count,error25,error26",rimStats)
fs.writeFileSync("motion.js","const movement="+JSON.stringify(movement)+",earInfo="+JSON.stringify(earInfo)+";\n")
const rough=csv("chin-edge")
assert(rough.length===291)
let chin=earInfo.map((_,i)=>rough.slice(3*i,3*i+3).map(r=>[round(r.reversalL+r.reversalR),Math.max(r.peakL,r.peakR),r.isolatedArea]))
let summary=[]
for(let group of ["same","all"])for(let v=0;v<3;v++){
 let a=chin.filter((_,i)=>group==="all"||!f[i].offset).map(q=>q[v])
 summary.push([group,["art",25,26][v],a.length,mean(a,0),mean(a,1),mean(a,2)])
}
save("chin-summary","group,version,count,reverse,peak,isolatedArea",summary)
fs.appendFileSync("motion.js","const chinStats="+JSON.stringify(chin)+";\n")
