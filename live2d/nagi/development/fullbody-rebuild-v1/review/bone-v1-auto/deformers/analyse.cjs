const fs=require("fs"),path=require("path"),assert=require("assert");
const temp=process.argv[2];
function lines(p){return fs.readFileSync(p,"utf8").trim().split(/\r?\n/)}
for(const i of [0,1])assert(fs.readFileSync(path.join(temp,"stage"+i+"_0.png")).equals(fs.readFileSync(path.join(temp,"stage2_0.png"))))
const frames=lines("../frames.csv").slice(1).map(l=>l.split(","));
const detail=lines(path.join(temp,"deform-detail.csv"));
const out=["motion,frame,art,offset,"+detail.shift()+",artX,artY,rotationError,warpError,finalError"];
const anchors=new Map(lines("../anchors.csv").slice(1).map(l=>{const a=l.split(",");return [a[0]+"-"+a[5],a]}));
for (let l of detail){
 const v=l.split(","),[f,name]=v, row=frames[f];
 if (!/^(Elbow_R|Cuff_[RL]|Forearm_R|Swap_Palm_thumb_IP_R|Hair_BangLong_C|Nose|Ear_L|Knee_L|Swap_LipOpen|Shoulder_R|Swap_ClosedLid_R)$/.test(name))continue;
 let a=anchors.get(f+"-"+name),res=",,,,";
 if(a&&a[11]&&Math.hypot(v[9]-a[9],v[10]-a[10])<.01){
  res=[a[11],a[12],...[5,7,9].map(k=>Math.hypot(v[k]-a[11],v[k+1]-a[12]).toFixed(3))].join(",");
  if([54,130,235,352,470].includes(+f)&&/Elbow_R|Swap_Palm_thumb_IP_R|Nose|Cuff_L/.test(name))console.log(f,name,res);
 }
 out.push(row.slice(1,5).join(",")+","+l+","+res);
}
fs.writeFileSync("parts.csv",out.join("\n")+"\n");
const drivers=lines("drivers.csv").slice(1).map(x=>x.split(","));
for(const kind of ["R","W"]){
 const all=drivers.filter(a=>a[1]==kind),active=all.filter(a=>+a[4]);
 console.log(kind,all.length,active.length,active.filter(a=>+a[3]).length,all.filter(a=>!+a[3]).length);
}
for(const [p,cols] of [["frames.csv",[4,5,7]],["between.csv",[2,4]]]){
 let rows=lines(p).slice(1).map(l=>l.split(","));
 console.log(p,rows.length,cols.map(k=>rows.reduce((a,b)=>+b[k]>+a[k]?b:a).join(",")));
}
