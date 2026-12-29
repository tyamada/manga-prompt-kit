const fs=require('fs'),rig=require('../rig-v1/rig.json')
const ids=new Set(['WarpLidL','WarpLidR','WarpNose','WarpLips',...rig.links.flatMap(r=>[r.warp,r.rotation])])
const sets={}
for(let folder of ['layers','reserve']){
 let [head,...rows]=fs.readFileSync(folder+'.csv','utf8').trim().split(/\r?\n/).map(l=>l.split(','))
 sets[folder]=rows.map(([name,target,x,y,w,h,count])=>{
 if(!ids.has(target)||!fs.existsSync(folder+'/'+name+'.png'))throw Error(name+' '+target)
 return {name,target,x:+x,y:+y,w:+w,h:+h,count:+count}
 })
}
fs.writeFileSync('data.js','const sets='+JSON.stringify(sets)+'\n')
console.log(sets.layers.length,sets.reserve.length,new Set(sets.layers.map(r=>r.target)).size)
