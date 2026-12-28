const fs=require("fs"),assert=require("assert");
function rows(file,n){
 const [h,...lines]=fs.readFileSync(file+".csv","utf8").trim().split(/\r?\n/);
 const keys=h.split(",");
 assert.equal(lines.length,n,file);
 return lines.map(l=>Object.fromEntries(l.split(",").map((val,i)=>[keys[i],val])));
}
const c=rows("comparison",567),a=rows("crown",567);
const mean=(r,f)=>(r.reduce((s,x)=>s+Number(f(x)),0)/r.length).toFixed(3);
const summary=["motion,frames,exact,mae77,mae78,focus77,focus78,better,worse,peakStep77,peakStep78,hairAreaError77,hairAreaError78,maxClear77,maxClear78"];
c.forEach((x,i)=>{
 assert(+x.total===i&&+a[i].total===i&&x.motion===a[i].motion);
 assert(Math.abs(x.offsetFrames)<=1);
 if(["idle","turn-v3"].includes(x.motion))assert.equal(+x.changedRGBA,0);
});
for(const m of new Set(c.map(x=>x.motion))){
 const r=c.filter(x=>x.motion===m),h=a.filter(x=>x.motion===m);
 const stats=[m,r.length,r.filter(x=>x.match==="exact").length,...["mae77","mae78","focus77","focus78"].map(k=>mean(r,x=>x[k])),
 r.filter(x=>+x.focus77>+x.focus78).length,r.filter(x=>+x.focus77<+x.focus78).length,
 ...[77,78].map(v=>Math.max(...r.map(x=>+x["step"+v]))),
 ...[77,78].map(v=>mean(h,x=>Math.abs(x["hair"+v]-x.hairArt))),
 ...[77,78].map(v=>Math.max(...h.map(x=>+x["transparent"+v])))];
 summary.push(stats.join(","));
}
console.log(summary.join("\n"));fs.writeFileSync("summary.csv",summary.join("\n")+"\n");
if(process.argv.includes("--full")){
 const v=rows("validation",567),b=rows("between",3962);
 for(const k of ["rigDifferences","maxVertexDeltaPx","maxAlphaDelta","visibleFlips","idlePixelDiff"])console.log(k,Math.max(...v.map(x=>+x[k])));
 console.log("between flips",b.reduce((s,x)=>s+Number(x.visibleFlips),0));
 v.forEach((r,i)=>{
  assert(+r.frame===i && +r.rigDifferences===0 && +r.visibleFlips===0 && +r.maxVertexDeltaPx<0.05 && +r.maxAlphaDelta<0.0001,JSON.stringify(r));
  if(c[i].motion==="idle")assert.equal(+r.idlePixelDiff,0);
 });
 b.forEach((r,i)=>assert(+r.sample===Math.floor(i/7)+(1+i%7)/8 && +r.visibleFlips===0,JSON.stringify(r)));
 const ref=JSON.parse(fs.readFileSync("viewer/Nagi.model3.json")).FileReferences;
 for(const f of [ref.Moc,...ref.Textures])assert(fs.statSync("viewer/"+f).size);
 for(const f of ["curves.csv","offsets.csv",...Object.values(ref.Motions).flat().map(x=>"viewer/"+x.File)])
 assert(fs.readFileSync(f).equals(fs.readFileSync("../v1-turn-r77/"+f)),f);
}
