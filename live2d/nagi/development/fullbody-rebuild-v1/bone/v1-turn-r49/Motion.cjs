const fs=require("fs")
let rows=fs.readFileSync("baseline.csv","utf8").trim().split(/\r?\n/).slice(1).map(l=>l.split(","))
if(rows.length!==8492)throw Error("incomplete")
let ids=rows.slice(0,44).map(r=>r[4])
let table=Array.from({length:97},(_,i)=>ids.map((id,j)=>{
 let sum=0,wt=0
 for(let h=Math.max(0,i-7);h<=Math.min(96,i+7);h++){
 let a=rows[h*88+j];if(+a[3]!==0||+a[6]<10)continue
 let w=Math.exp(-((i-h)**2)/13)*Math.min(1,(a[6]-a[7])/85)
 sum+=w*Math.max(-2,Math.min(2,+a[9]));wt+=w
 }
 let amt=/Crown/.test(id)?.12:/FineR|OuterL|InnerL|Center/.test(id)?.17:/Bang|Short|Temple/.test(id)?.07:.13
  let protect=/Long|BackWisp|SideBack/.test(id)?[6,36.5,42,47.5,59.5,60,66,85.5]:[35.5,74]
 if(!/Crown|BackCore|BackInner/.test(id)){
 let distance=Math.min(...protect.map(p=>Math.abs(i-p)))
 amt*=Math.sin(Math.PI*.5*Math.min(1,Math.max(0,(distance-.5)/3)))**2
 }
 return +(amt*sum/(wt+.28)*Math.min(1,i/6,(96-i)/6)**2).toFixed(5)
}))
fs.writeFileSync("curves.csv",[ids,...table].map(a=>a.join(",")).join("\n")+"\n")
for(let [name,start] of [["turn-v3",0],["all",398]]){
 let file="viewer/"+name+".motion3.json",m=JSON.parse(fs.readFileSync("../v1-turn-r48/"+file))
 ids.forEach((Id,j)=>{
 let Segments=start?[0,0]:[]
 table.forEach((a,i)=>{if(Segments.length)Segments.push(0);Segments.push(+((i+start)/30).toFixed(8),a[j])})
 Segments.push(0,m.Meta.Duration,0)
 m.Curves.push({Target:"Parameter",Id,Segments})
 m.Meta.TotalSegmentCount+=(Segments.length-2)/3;m.Meta.TotalPointCount+=(Segments.length+1)/3
 })
 m.Meta.CurveCount=m.Curves.length;fs.writeFileSync(file,JSON.stringify(m)+"\n")
}
console.log(ids.filter((id,j)=>!table.some(a=>a[j])))
