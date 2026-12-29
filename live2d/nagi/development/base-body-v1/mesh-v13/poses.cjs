const fs=require('fs'),{params}=require('../rig-v1/rig.json')
let rows=[params.map(p=>p.id).join(' ')]
for(let [k,n] of Object.entries({wave:82,explain:85,bow:81,shift:103,turn:97,mouth:63})){
 let {Curves}=require('../rig-v1/motions/'+k+'.motion3.json')
 for(let i=0;i<n;i++)rows.push([k,i,...params.map(p=>Curves.find(c=>c.Id===p.id)?.Segments[3*i+1]??0)].join(' '))
}
fs.writeFileSync(process.argv[2]+'/poses.txt',rows.join('\n'))
fs.writeFileSync(process.argv[2]+'/ranges.txt',params.map(p=>[p.id,p.base,p.scale].join(' ')).join('\n'))
