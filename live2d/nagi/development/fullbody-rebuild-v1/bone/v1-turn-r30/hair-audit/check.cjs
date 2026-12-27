const fs=require('fs'),vm=require('vm'),assert=require('assert')
let elements={},get=id=>elements[id]??={add(){},getContext(){return {drawImage(){},fillRect(){},clearRect(){}}}}
const ctx={document:{getElementById:get,createElement:get},Option:class{},Image:class{}}
vm.runInNewContext(['data.js','masks.js'].map(x=>fs.readFileSync(x,'utf8')).join('\n')+fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0],ctx)
const run=vm.runInNewContext('(i,j)=>{load(i);choose(j);return [pic.src,rows[i*41+j],masks[frames[i]]]}',ctx)
let count=0,small=0
for(let i=0;i<35;i++){
 let totals=Array(42).fill(0),fills=totals.slice()
 for(let j=0;j<41;j++){
 let [src,r,a]=run(i,j)
 if(j===0){
 assert(fs.existsSync(src)&&fs.existsSync('mask/'+r.frame+'.png'))
 for(let k=0;k<a.length;k+=3){totals[a[k+2]&63]+=a[k+1];if(a[k+2]>63)fills[a[k+2]&63]+=a[k+1]}
 }
 assert(src==='views/'+r.frame+'.jpg'&&totals[j+1]===r.pixels&&fills[j+1]===r.fill)
 assert(!/undefined|NaN/.test(get('list').innerHTML+get('stats').textContent))
 if(j<40){count++;if(r.commonN<90)small++}
 }
}
console.log({count,small})
