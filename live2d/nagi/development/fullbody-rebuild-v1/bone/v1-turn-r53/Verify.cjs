const fs=require("fs")
const m=JSON.parse(fs.readFileSync("viewer/Nagi.model3.json")).FileReferences
for(let f of [m.Moc,...m.Textures,...Object.values(m.Motions).flat().map(c=>c.File)])if(!fs.existsSync("viewer/"+f))throw Error(f)
let [ids,...r]=fs.readFileSync("curves.csv","utf8").trim().split(/\r?\n/).map(l=>l.split(','))
for(let [name,start] of [["turn-v3",0],["all",398]]){
 let obj=JSON.parse(fs.readFileSync("viewer/"+name+".motion3.json")),seg=0
 if(obj.Curves.length!==45)throw Error(name)
 for(let c of obj.Curves){
 let s=c.Segments
 for(let i=2;i<s.length;i+=3){if(s[i]!==0||s[i+1]<=s[i-2])throw Error(name);seg++}
 if(c.Id==="ParamBoneFrame")continue
 let j=ids.indexOf(c.Id)
 for(let t=0;t<=96;t++){
 let i=(t+(start?1:0)+(j===0?Math.max(0,Math.min(6,t-80)):0))*3; if(j===0&&t>=80&&t<=85){let x=fs.readFileSync("offsets.csv","utf8").trim().split(/\r?\n/); if(Math.abs(30*s[i+3]-start-t-.5)>1e-5||s[i+4]!==+x[1+(t-80)*2].split(",")[1])throw Error(c.Id)}
 if(s[i+1]!==+r[t][j]||Math.abs(30*s[i]-start-t)>1e-5)throw Error(c.Id)
 }}
 if(obj.Meta.TotalSegmentCount!==seg||obj.Meta.TotalPointCount!==seg+45)throw Error(name)
}
new Function(fs.readFileSync("index.html","utf8").split('<script>')[1].split('</script>')[0])
console.log("PASS")
