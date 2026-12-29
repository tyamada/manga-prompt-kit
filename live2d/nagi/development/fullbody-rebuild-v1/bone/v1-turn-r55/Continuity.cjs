const fs=require('node:fs');
function scores(v){
 const groups={};
 for(const line of fs.readFileSync('tracks'+v+'.csv','utf8').trim().split(/\r?\n/).slice(1)){
 const [id,...fields]=line.split(',');
 (groups[id]??=[]).push(fields.map(Number));
 }
 return Object.fromEntries(Object.entries(groups).map(([id,a])=>{
 if(a.length!==193||a.some((e,i)=>e[0]!==i))throw Error(id);
 const b=a.slice(2,192);
 const max=f=>Math.max(...b.map(f));
 const diff=j=>max((e,i)=>Math.abs(e[j]-a[i+1][j]));
 return [id,[max(e=>e[7]),Math.max(...b.slice(0,-1).map(e=>e[8])),diff(3),diff(4),diff(6),b.reduce((s,e)=>s+e[7],0)/b.length]];
 }));
}
const a=scores(54),b=scores(55),ids=Object.keys(a),names=['step','accel','lengthStep','widthStep','tipYStep','meanStep'];
const rows=ids.sort().map(id=>[id,...a[id],...b[id]].map(x=>typeof x==='number'?x.toFixed(5):x));
fs.writeFileSync('continuity.csv',[[ 'mesh',...[54,55].flatMap(v=>names.map(k=>k+v))],...rows].map(r=>r.join(',')).join('\n')+'\n');
names.forEach((n,i)=>console.log(n,...[a,b].map(x=>Math.max(...ids.map(id=>x[id][i])).toFixed(5)),...[-1,0,1].map(s=>ids.filter(id=>Math.sign(Math.round((b[id][i]-a[id][i])*1e5))===s).length)));
