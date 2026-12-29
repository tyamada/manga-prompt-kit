const fs=require("fs")
const csv=f=>fs.readFileSync(f,'utf8').trim().split(/\r?\n/).map(s=>s.split(','))
let [ids,...src]=csv("../v1-turn-r49/curves.csv"),fit=csv("fit.csv").slice(1).map(row=>row.map(Number))
const trial=csv('trial-zones.csv').slice(1).map(r=>r.map(Number))
function adjust(id,i){
 if(id==="ParamLockFineR")return ({81:-.12,82:-.48,83:-.17,84:-.49,85:-.36,86:-.08})[i]||0
 let side=id.endsWith("_R")?0:1
 let zone=/Crown/.test(id)?0:/ShortEar|Temple|BangOuter|ShortSide/.test(id)?2:/SideBack|BackWisp|BackInner|BackCore/.test(id)?4:-1
 if(zone<0)return 0
 let num=0,den=0
 for(let [t,z,a,b,c] of fit){
 if(z!==zone+side||Math.abs(t-i)>7)continue
 let w=Math.exp(-((t-i)**2)/11)
 let opt=(a-c)/(2*Math.max(6,a+c-2*b))
 num+=w*Math.min(1,Math.max(-1,opt))*Math.min(1,Math.max(0,b-Math.min(a,c))/24)
 den+=w
 }
 let fade=Math.min(1,i/6,(96-i)/6)
 if(zone===2)fade*=Math.min(1,Math.min(...[6,26,35.5,57,71,74,78,82,86,92].map(v=>Math.max(0,Math.abs(i-v)-.5)))/2.5)
 if(zone===4)fade*=Math.min(1,Math.min(...[6,36.5,42,47.5,59.5,66,85.5].map(v=>Math.max(0,Math.abs(i-v)-.5)))/3)
 if(zone>0){
 let score=0,scale=0
 for(let [k,z,dt,ref,a,b] of trial){
 if(z!==2+side&&z!==4+side||Math.abs(k/2-i)>5)continue
 let w=Math.exp(-((k/2-i)**2)/6)
 score+=w*Math.max(-60,Math.min(60,a-b));scale+=w
 }
 fade*=Math.min(1,Math.max(0,(score/scale+1)/7))
 if(side===1)fade*=Math.max(0,Math.min(1,(i-61)/4,(80-i)/3))
 if(side===0)fade*=Math.max(0,Math.min(1,(91-i)/3))
 }
 return num/(den+.05)*[.61,0,.46,0,.58][zone]*fade
}
let table=src.map((row,i)=>row.map((v,j)=>+Math.min(1,Math.max(-1,+v+adjust(ids[j],i))).toFixed(5)))
const fine=[-.2,-.4,-.6,-.8,-.6,-.4,-.8,-.8,-.6,-.4,-.2]
for(let k=162;k<=170;k+=2)table[k/2][0]=fine[k-161]
fs.writeFileSync("offsets.csv","half,key\n"+fine.map((v,i)=>[i+161,v].join(",")).join("\n")+"\n")
fs.writeFileSync("curves.csv",[ids,...table].map(a=>a.join(",")).join("\n")+"\n")
for(let [name,start] of [["turn-v3",0],["all",398]]){
 let file="viewer/"+name+".motion3.json",m=JSON.parse(fs.readFileSync("../v1-turn-r48/"+file))
 ids.forEach((Id,j)=>{
 let Segments=start?[0,0]:[]
 table.forEach((a,i)=>{if(Segments.length)Segments.push(0);Segments.push(+((i+start)/30).toFixed(8),a[j]);if(j===0&&i>=80&&i<=85)Segments.push(0,+((i+start+.5)/30).toFixed(8),fine[i*2-160])})
 Segments.push(0,m.Meta.Duration,0)
 m.Curves.push({Target:"Parameter",Id,Segments})
 m.Meta.TotalSegmentCount+=(Segments.length-2)/3;m.Meta.TotalPointCount+=(Segments.length+1)/3
 })
 m.Meta.CurveCount=m.Curves.length;fs.writeFileSync(file,JSON.stringify(m)+"\n")
}
console.log(ids.filter((id,j)=>!table.some(a=>a[j])))
