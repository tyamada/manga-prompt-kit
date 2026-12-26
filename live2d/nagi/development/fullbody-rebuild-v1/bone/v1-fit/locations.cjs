const fs=require('fs')
const rows=fs.readFileSync('../../rigs/v1/Bone/frames.csv','utf8').trim().split(/\r?\n/).slice(1)
let out=['total,joint,x,y,zCm,radius']
for(const row of rows){
 const [t,name,f]=row.split(',')
 const p=name==="wave-v5"?require("./wave-positions.json"):require('../../skeleton/'+(name==='idle'?'wave-v5':name)+'/motion.json').positions
 const markers={crown:28,head:64,fringe:34,chin:20,nose:9,mouth:14,waist:50}
 for(const side of ['R','L']){
  for(const [key,r] of Object.entries({eye:15,ear:15,shortHair:23,longHair:23,shoulder:28,elbow:29,wrist:22,palm:26,hip:36,knee:28,ankle:22,foot:22,thumbTip:8,indexTip:8,middleTip:8,ringTip:8,littleTip:8}))markers[key+'.'+side]=r
 }
 for(const [key,r] of Object.entries(markers)){
  const [x,y,z]=p[key][+f]
  out.push([t,key,Math.round(256-x*5.5),Math.round(975-y*5.5),z.toFixed(3),r].join(','))
 }
}
fs.writeFileSync(process.argv[2]+'/locations.csv',out.join('\n')+'\n')
