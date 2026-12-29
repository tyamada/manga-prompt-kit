const fs=require('fs'),{out,names}=require('../motion-v5/frames.json')
const poses=fs.readFileSync(process.argv[2]+'/poses.txt','utf8').trim().split(/\r?\n/)
let ids=poses.shift().split(' '),rows=[]
for(let [i,line] of poses.entries()){
 let [m,f,...v]=line.split(' '),p=out[m][+f],at=n=>{let j=11+names.indexOf(n+'.R')*3;return [592+p[j]*8.53254,1529-p[j+2]*8.53254]},[x,y]=at('Wrist'),[u,w]=at('Palm')
 let idx=({wave:[32,68],explain:[19,61]}[m]??[]).find(t=>f>=t-4&&f<t+4)
 if(idx)rows.push([i,m,f,idx,x,y,Math.atan2(w-y,u-x),Math.hypot(w-y,u-x),...['AWristR','Cup','Pad','AElbowR'].map(n=>+v[ids.indexOf('Param'+n)])].join(' '))
}
fs.writeFileSync(process.argv[2]+'/tracks.txt',rows.join('\n'))
const seq=poses.map(line=>{
 const [k,f]=line.split(' '),p=out[k][+f]
 return [k,f,...['Shoulder.R','Elbow.R','Palm.R'].flatMap(n=>{let j=11+names.indexOf(n)*3;return [(592+p[j]*8.53254)/2,(1529-p[j+2]*8.53254)/2]})].join(' ')
})
fs.writeFileSync(process.argv[2]+'/joints.txt',seq.join('\n'))
