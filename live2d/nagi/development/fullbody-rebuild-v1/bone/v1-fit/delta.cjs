const fs=require("fs"), assert=require("assert");
function csv(file){
 const [h,...lines]=fs.readFileSync(file+".csv","utf8").trim().split(/\r?\n/);
 const keys=h.split(",");
 return lines.map(l=>Object.fromEntries(l.split(",").map((v,i)=>[keys[i],v!==""&&isFinite(+v)?+v:v])));
}
const before=csv("../v1-auto/comparison"),after=csv("comparison");
const orig=csv("../../review/bone-v1-auto/anchors"),now=csv("anchors");
assert(after.length===567&&now.length===15876);
const rows=["total,motion,localSeconds,id,offsetFrames,areaBefore,areaAfter,delta,IoUbefore,IoUafter,stepBefore,stepAfter"];
const labels=["total","motion","id","offsetFrames","frame"];
const summaries=["motion,count,better,worse,equal,meanBefore,meanAfter,exactBefore,exactAfter,meanIoUBefore,meanIoUAfter,worstChangeFrame,worstChange"];
for(const [i,r] of after.entries()){
 const p=before[i];assert(labels.every(k=>p[k]===r[k]));
 r.delta=+(r.regionMAE-p.regionMAE).toFixed(3);
 rows.push([i,r.motion,r.localSeconds,r.id,r.offsetFrames,p.regionMAE,r.regionMAE,r.delta,p.regionIoU,r.regionIoU,p.stepMAE,r.stepMAE].join(","));
}
for(const m of new Set(after.map(r=>r.motion))){
 const a=after.filter(x=>x.motion===m),w=a.reduce((x,y)=>x.delta>=y.delta?x:y);
 function means(field,group=a){return [before,after].map(set=>+(group.reduce((s,r)=>s+set[r.total][field],0)/group.length).toFixed(5))}
 summaries.push([m,a.length,...[-1,1,0].map(s=>a.filter(r=>Math.sign(r.delta)===s).length),...means("regionMAE"),...means("regionMAE",a.filter(r=>!r.offsetFrames)),...means("regionIoU"),w.total,w.delta].join(","));
}
console.log(summaries.join("\n"));
const samples=["total,joint,oldBoneError,newBoneError,oldMeshError,newMeshError"];
for(const [i,q] of now.entries()){
 const p=orig[i];assert(q.total===p.total&&q.joint===p.joint&&q.art===p.art);
 if(q.artX==="")continue;
 samples.push([q.total,q.joint,p.boneArt,q.boneArt,p.meshArt,q.meshArt].join(","));
}
for(const [k,v] of Object.entries({changes:rows,overview:summaries,landmarks:samples}))fs.writeFileSync(k+".csv",v.join("\n")+"\n");
for(const file of ["between","idle"])assert(csv(file).every(r=>!(r.visibleFlips||r.changedFromPreviousVersion)));
