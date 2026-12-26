const fs=require('fs')
const get=f=>fs.readFileSync(f,'base64')
const ls=fs.readFileSync('manifest.csv','utf8').trim().split(/\r?\n/).slice(1).map(line=>{
 const [,name,type,src,target,x,y]=line.split(',')
 return {name,type,target,x:+x,y:+y,png:get('parts/'+type+'/'+name+'.png')}
})
let data={ls,src:{png:get('../../../nagi-fullbody-new-art-v3/art/idle.png')},map:{png:get('preview/map.png')}}
fs.writeFileSync('index.html',fs.readFileSync('viewer.tpl','utf8').replace('/*DATA*/',JSON.stringify(data)))
