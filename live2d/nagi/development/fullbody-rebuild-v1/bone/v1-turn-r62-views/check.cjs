const fs=require('fs'),assert=require('assert')
const read=f=>{let [keys,...a]=fs.readFileSync(f+'.csv','utf8').trim().split(/\r?\n/).map(s=>s.split(','));return a.map(v=>Object.fromEntries(keys.map((k,i)=>[k,v[i]])))}
const m=read('motion'), w=read('whole')
const avg=(rows,col)=>+(rows.reduce((v,r)=>v+(+r[col]),0)/rows.length).toFixed(2)
assert(m.length===193*8&&w.length===193*4)
assert(read('paths').length===193*24&&read('stations').length===8*12*11&&read('locks').length===96)
for(let r of [m,w])for(let g of ['back','long'])for(let model of ['fixed','bend','live']){
 let a=r.filter(x=>x.model===model&&x.group===g);if(!a.length)continue
 assert(a.every((x,i)=>+x.k===i&&+x.iou>=0&&+x.iou<=100))
 let peak=a.reduce((x,y)=>+x.step>+y.step?x:y)
 console.log(r===m?'art':'r62',g,model,avg(a,'iou'),avg(a,'edgeMissPct'),avg(a,'overlap'),peak.k,peak.step,...[46,144].map(k=>a[k].iou))
}
const data=Array.from({length:193},(_,k)=>m.filter(r=>+r.k===k&&r.model!=='art').map(r=>+r.iou))
assert(data.every(x=>x.length===6&&x[0]===x[2]))
console.log('better',data.filter(x=>x[3]>x[1]).length, 'worse',data.filter(x=>x[3]<x[1]).length)
console.log('direct',m.filter(x=>+x.offset===0&&x.type==='original'&&x.model==='fixed'&&x.group==='back').length)
fs.writeFileSync('data.js','const data='+JSON.stringify(data)+'\n')
assert(read('pieces').length===1520&&read('pieces').every(x=>+x.sourceSamples>0))
assert(read('tips').length===193*28)
new Function(fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0])
for(const name of ['front','right45','right90','right135','back','left135','left90','left45'])assert(fs.statSync('views/'+name+'.png').size>1000)
for(const name of ['orbit','compare'])assert(fs.statSync(name+'.mp4').size>10000)
