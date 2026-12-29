const create=require('./live.js'),m=require('./skeleton.json'),s=create(m);
const results=[],poses=require('./poses.json');
const fs=require('fs'), times=[];
let file=fs.openSync('samples.bin','w');let seed=743,random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
let lastV=s.current.q.slice();
function run(name,n){
 let begin=times.length,top=0,acc=0,prev=s.current.q,velocity=lastV,overlap=-1e3,warn=0;
 for(let i=0;i<n;i++){
 let t=performance.now(),{p,q,parts}=s.tick();times.push(performance.now()-t);
 if(s.warning)warn++;
 const d=q.map((v,j)=>v-prev[j]);top=Math.max(top,...d.map(Math.abs));acc=Math.max(acc,...d.map((v,j)=>Math.abs(v-velocity[j])));
 overlap=Math.max(overlap,p['Wrist.R'][0]-p['Wrist.L'][0]);prev=q;velocity=d;
 let row=new Float64Array(6584);row.set(q);let index=104;
 for(let part of parts)for(let ring of part)for(let point of ring){row.set(point,index);index+=3}
 fs.writeSync(file,Buffer.from(row.buffer))
 }
 lastV=velocity;results.push({name,begin,n,step:top,second:acc,overlap,warn,residual:Math.max(...s.current.q.map((v,i)=>Math.abs(v-s.target[i])))});
 console.log(name,top.toFixed(2),acc.toFixed(2),overlap.toFixed(1),warn,Math.max(...s.current.q.map((v,i)=>Math.abs(v-s.target[i]))).toFixed(2));
}
for(let k of ['crossArms','sit','crouch']){
 s.target.fill(0)
 if(k==='crossArms')for(let t of ['.R','.L']){s.set('Shoulder'+t,[-24,29,37]);s.set('Elbow'+t,[119,45]);s.set('Wrist'+t,[-32,14]);s.set('Clavicle'+t,[19,-6])}
 else for(let [j,v] of Object.entries(require('../koyomi-base-skeleton-v6/motions/'+k+'.json').degrees))s.set(j,v[60])
 run(k,115);s.target.fill(0);run('return',145)
}
for(let k of ['手振り','片脚上げ','両腕上げ','握り込み']){
 for(let [j,a] of Object.entries(poses[k]))s.set(j,a);
 run(k,115);s.target.fill(0);run('return',140)
}
for(let j=0;j<8;j++){
 s.axes.forEach((a,i)=>s.target[i]=a.min+(a.max-a.min)*(j%2?Math.round(random()):random()));run('random',40)
}
s.target.fill(0);run('return',200)
times.sort((a,b)=>a-b)
console.log(times.length,[.5,.95,.99,1].map(p=>times[Math.ceil(p*times.length)-1]))
fs.closeSync(file)
fs.writeFileSync('timing.json',JSON.stringify({engine:process.version,frames:times.length,stats:[.5,.95,.99,1].map(p=>times[Math.ceil(p*times.length)-1]),results},null,2)+'\n')
