const fs=require("fs")
let [head,...lines]=fs.readFileSync("../v1-turn-r19/all.csv","utf8").trim().split(/\r?\n/)
let rows=lines.map(l=>Object.fromEntries(l.split(",").map((v,i)=>[head.split(",")[i],v])))
let out=["frame,part,edge,width,tx,ty"]
for(let i=0;i<97;i++)for(let p of ["shortL","shortR","front","backL","backR"]){
 let sample=rows.filter(r=>r.part===p&&r.offset==="0"&&Math.abs(r.frame-i)<=6)
 let values=["edge","width","tipX","tipY"].map(key=>{
  let n=0,d=0
  for(let r of sample){
   let v=r[key+"Error19"]
   if(v==="")continue
   let w=Math.exp(-((i-r.frame)**2)/7)
   n+=w;d-=w*Math.max(-5,Math.min(5,+v))
  }
  return (d/Math.max(.5,n)).toFixed(4)
 })
 out.push([i,p,...values].join(","))
}
fs.writeFileSync("detail.csv",out.join("\n")+"\n")
