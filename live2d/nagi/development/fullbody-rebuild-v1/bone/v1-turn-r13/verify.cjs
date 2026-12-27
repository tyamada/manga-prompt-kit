const fs=require('fs'),vm=require('vm'),assert=require('assert')
function read(f){let [h,...r]=fs.readFileSync(f+'.csv','utf8').trim().split(/\r?\n/);return r.map(l=>Object.fromEntries(l.split(',').map((v,j)=>[h.split(',')[j],+v])))}
let a=read('validation'),b=read('between'),c=read('preserve'),d=read('../v1-fit/joints')
console.log(a.length,a.filter(i=>i.idlePixelDiff===0).length,b.length,c.length,Math.max(...d.map(i=>i.maxLengthErrorCm)))
assert(a.length===567&&b.length===3962&&c.length===567&&d.length===567);assert(a.every(i=>!i.rigDifferences&&!i.visibleFlips&&i.idlePixelDiff<=0)&&b.every(i=>!i.visibleFlips)&&c.every(i=>!i.maxOpacityChange&&!i.changedOrders&&!i.chinChanges&&!i.longChanges&&!i.neckChanges&&(!i.changedMeshes||i.total>398&&i.total<494)))
for(let v of JSON.stringify(JSON.parse(fs.readFileSync('viewer/Nagi.model3.json'))).matchAll(/"([^"]+\.(?:json|png|moc3))"/g))assert(fs.existsSync('viewer/'+v[1]))
for(let p of ['eye','face']){
 process.chdir(p)
 const els={},get=k=>els[k]??={value:0},ctx={document:{getElementById:get}}
 vm.runInNewContext(fs.readFileSync('data.js','utf8')+fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0],ctx)
 for(let i=0;i<97;i++)for(let j=0;j<(p==='face'?4:2);j++){get('side').value=j;ctx.show(i);assert(!/NaN|undefined/.test(get('chart').innerHTML));assert(fs.existsSync(get('pair').src)&&fs.existsSync(get('ref').src))}
 assert(!/NaN|undefined/.test(fs.readFileSync('summary.csv','utf8')))
 console.log(p,'PASS')
 process.chdir('..')
}
