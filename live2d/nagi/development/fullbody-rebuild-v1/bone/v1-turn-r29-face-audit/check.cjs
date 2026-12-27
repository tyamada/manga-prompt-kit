const fs=require('fs'),vm=require('vm'),assert=require('assert')
let els={},get=id=>els[id]??={selectedIndex:0,add(){},getContext(){return {clearRect(){},drawImage(){},fillRect(){}}}}
let ctx={Option:class{},Image:class{},document:{createElement:get,getElementById:get}}
vm.runInNewContext(['data.js','mask.js'].map(x=>fs.readFileSync(x,'utf8')).join('\n')+fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0],ctx)
const run=vm.runInNewContext('(i,j)=>{load(i);choose(j);return [pic.src,rows[i*45+j],mask[frames[i]],geom[i].frame,neck[2*i].frame,gaps[2*i].frame]}',ctx)
let used=0,hid=0
for(let i=0;i<35;i++){
 let n=Array(256).fill(0)
 for(let j=0;j<45;j++){
 get('region').selectedIndex=j%6
 let [src,r,a,f,g,h]=run(i,j)
 if(!j){
 assert(fs.existsSync(src))
 for(let k=0;k<a.length;k+=3)n[a[k+2]]+=a[k+1]
 }
 assert(src==='views/'+r.frame+'.png'&&n[j+1]===r.visible&&n[j+129]===r.covered&&f===r.frame&&g===f&&h===f)
 assert(!/undefined|NaN/.test(get('list').innerHTML+get('stats').textContent))
 used+=r.visible>0;hid+=r.covered>0
 }
}
console.log(used,hid)
