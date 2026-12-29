const fs=require('fs'),j=require('../skeleton-v5/skeleton.json').j,{names,out}=require('./frames.json')
const read=f=>fs.readFileSync(f,'utf8').trim().split(/\r?\n/).map(l=>l.split(','))
const refs=read('references.csv'),data=read('projection.csv').slice(1),poses={}
const manifest=['pose,seconds,view,path,sha256']
for(let [id,v,n,x,y]of data){
 let q=poses[id]??={}
 if(!q[v]){
 let path='art/'+id+'-'+v+'.png',b=fs.readFileSync(path)
 if(b.readInt32BE(16)!=1184||b.readInt32BE(20)!=1586)throw Error(path)
 manifest.push([id,(id.split('-')[1]/30).toFixed(6),v,path,require('crypto').createHash('sha256').update(b).digest('hex')])
 q[v]=[]
 }
 q[v].push(+x,+y)
}
if(manifest.length!==337||data.length!==336*91||data.some(r=>+r[6]||+r[8]))throw Error('coverage')
for(let i of [5,7])console.log(data.reduce((o,r)=>(+r[i]&&(o[r[2]]=(o[r[2]]||0)+1),o),{}))
console.log('ref offsets',refs.filter(r=>r[1]!=r[2]).length)
fs.writeFileSync('manifest.csv',manifest.join('\n')+'\n')
fs.writeFileSync('gallery.js','const frames='+JSON.stringify(Object.entries(poses).map(([id,views],i)=>({id,views,ref:refs[i]})))+',names='+JSON.stringify(names)+',parents='+JSON.stringify(names.map(n=>names.indexOf(j[n].parent)))+'\n')
let rows=['motion,frame,fromFrame,maxTravelCm,joint,maxTravelFrame,maxSecondDiffCm,secondJoint,secondFrame'],all=read('continuity.csv').slice(1)
for(let [m,seq]of Object.entries(out)){
 let error=0
 for(let [f,r]of seq.entries())for(let [i,n]of names.entries()){
 let a=r.slice(11+i*3,14+i*3),k=names.indexOf(j[n].parent)
 if(k>=0)error=Math.max(error,Math.abs(Math.hypot(...a.map((v,t)=>v-r[11+3*k+t]))-j[n].cm))
 if((!f||f===seq.length-1||n.includes('Floor'))&&a.some((x,t)=>Math.abs(x-j[n].p[t])>1e-8))throw Error(n)
 }
 if(error>1e-8)throw Error(m)
 let group=all.filter(r=>r[0]===m),max=(g,i)=>g.reduce((a,b)=>+a[i]>+b[i]?a:b)
 console.log(m,seq.length,error.toExponential(2),max(group,3).slice(1,5),max(group,5).slice(5,7))
 let last=0
 for(let f of [...require('./times.json')[m].slice(1),seq.length-1]){
 let g=group.slice(last+1,f+1),s=max(g,3),a=max(g,5)
 rows.push([m,f,last,s[3],s[4],s[1],a[5],a[6],a[1]].join(','));last=f
 }
}
fs.writeFileSync('intervals.csv',rows.join('\n')+'\n')
