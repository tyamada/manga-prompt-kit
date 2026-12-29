const {out,names}=require('../motion-v5/frames.json')
const fs=require('fs')
const rows=fs.readFileSync('frames.csv','utf8').trim().split(/\r?\n/).slice(2)
let lines=[]
for(let i=1;i<rows.length;i++){
 let [k,s]=rows[i].split(','),f=+s
 if(f===0||Math.abs(parseFloat(rows[i-1].split(',')[14])-parseFloat(rows[i].split(',')[14]))<.5)continue
 for(let j=-2;j<=1;j++){
 const p=out[k][f+j],ix=names.indexOf("Palm.R")*3+11
 lines.push([i+j,k,f+j,Math.round((592+8.53254*p[ix])/2),Math.round((1529-8.53254*p[ix+2])/2)].join(' '))
 }
}
fs.writeFileSync(process.argv[2]+'/switch.txt',lines.join('\n'))
