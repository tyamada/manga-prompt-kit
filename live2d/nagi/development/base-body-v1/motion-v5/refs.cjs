const fs=require('fs'),path=require('path')
const timings={wave:[81,13,26,...Array.from({length:19},(_,i)=>i+28),...Array.from({length:16},(_,i)=>47+i),63,69],explain:[84,...Array.from({length:22},(_,i)=>i+10),32,33,34,35,36,37,45,56,64],bow:[80,16,28,40,56,64],shift:[102,15,28,50,68,85],turn:[96,12,23,24,36,48,60,72,84],mouth:[62,9,13,20,28,36,45,48,53]}
const refs=[]
for(let [name,[end,...frames]] of Object.entries(timings)){
 let dir='../../fullbody-rebuild-v1/artwork/'+name+'-v1'
 let files=[]
 if(name==='explain'){
 dir='../../nagi-fullbody-new-art-v3-explain-midpoints-v1'
 for(let l of fs.readFileSync(dir+'/README.md','utf8').split('\n'))if(/^\| \d/.test(l))for(let m of l.matchAll(/\]\(([^)]+\.png)\)/g))files.push([+l.split('|')[3]-6,m[1]])
 }else{
 let [head,...lines]=fs.readFileSync(dir+'/front.csv','utf8').trim().split(/\r?\n/).map(l=>l.split(','))
 files=lines.map(row=>[+row[head.indexOf('frame')],row[head.indexOf('path')]])
 }
 frames.forEach(f=>{
 let [t,p]=files.sort((a,b)=>Math.abs(a[0]-f)-Math.abs(b[0]-f))[0]
 let file=path.relative('.',path.join(dir,p)).replaceAll('\\','/')
 if(!fs.existsSync(file)||!file.startsWith('../../nagi-fullbody-new-art-v3'))throw Error(file)
 refs.push([name,f,t,file].join(','))
 })
}
fs.writeFileSync('references.csv',refs.join('\n')+'\n');fs.writeFileSync('times.json',JSON.stringify(timings,null,2)+'\n')
