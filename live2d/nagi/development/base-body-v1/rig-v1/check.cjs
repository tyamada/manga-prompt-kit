const fs=require('fs'),{names,out}=require('../motion-v5/frames.json'),{j}=require('../skeleton-v5/skeleton.json'),{unit,params}=require('./rig.json'),depth=require('./depth.json'),tmp=process.argv[2]
let sorted=fs.readFileSync(tmp+'/rig.txt','utf8').trim().split(/\r?\n/).filter(l=>l.startsWith('B ')).map(l=>names.find(n=>n.replace('.','')===l.split(' ')[1]))
const log=['motion,frame,positionPx,name,connectionPx,lengthCm,stepErrorPx,expressionErrorPx'],preview={}
const faceRows=fs.readFileSync(tmp+"/face.csv","utf8").trim().split(/\r?\n/).map(l=>l.split(",").map(Number))
let last,peak=[0,0,0,0]
for(let [k,line]of fs.readFileSync(tmp+'/eval.csv','utf8').trim().split(/\r?\n/).entries()){
 const [m,f,...vals]=line.split(','),raw=out[m][f],p={},err={},xyz={},origin={}
 let o=0,dist=0,gap=0,bone=0,step=0,bad=''
 for(let n of sorted){
 let i=names.indexOf(n),a=11+3*i,b=j[n].parent
 origin[n]=[+vals[o++],+vals[o++]]
 p[n]=b?[+vals[o++],+vals[o++]]:origin[n]
 let [x,y]=p[n]
 err[n]=[x-592-unit*raw[a],y-1529+unit*raw[a+2]]
 xyz[n]=[(x-592)/unit,depth[k][i],(1529-y)/unit]
 let d=Math.hypot(...err[n])
 if(d>dist){dist=d;bad=n}
 if(+f)step=Math.max(step,Math.hypot(...err[n].map((v,t)=>v-last[n][t])))
 if(b){
 gap=Math.max(gap,Math.hypot(...origin[n].map((v,t)=>v-p[b][t])))
 bone=Math.max(bone,Math.abs(Math.hypot(...xyz[n].map((v,t)=>v-xyz[b][t]))-j[n].cm))
 }
 }
 const face=faceRows[k],head=p.Head
 let ref=[...p["Eye.R"],17-15.5*raw[1],...p["Eye.L"],17-15.5*raw[1],head[0]+81.23*raw[3],head[1]+unit*(9.52*raw[7]+3.1*raw[10]),7,head[0]+71.67*raw[3],head[1]+unit*(8.4*raw[7]+(5.65+.48*raw[0])*raw[10]),1.6+10*raw[0]]
 const faceErr=Math.max(...ref.map((v,i)=>Math.abs(v-face[i])))
 if(!(faceErr<.01))throw Error([m,f,faceErr,ref,face])
 last=err
 peak=peak.map((v,i)=>Math.max(v,[dist,gap,bone,step][i]))
 log.push([m,f,dist,bad,gap,bone,step,faceErr].join(','))
 ;(preview[m]??=[]).push(names.flatMap(n=>p[n].map(x=>+x.toFixed(3))))
}
console.log(peak)
console.log(log.slice(1).sort((a,b)=>+b.split(',')[2]-a.split(',')[2]).slice(0,2))
fs.writeFileSync('verification.csv',log.join('\n')+'\n')
if(log.length!==512||!peak.every(x=>x<.01))throw Error('projection')
fs.writeFileSync('points.js','const rig='+JSON.stringify({names,faceRows,parent:names.map(n=>names.indexOf(j[n].parent)),preview,art:require('../motion-v5/times.json')})+'\n')
