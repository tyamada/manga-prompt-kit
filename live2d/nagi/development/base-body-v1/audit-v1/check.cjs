const fs=require('fs'),vm=require('vm'),assert=require('assert'),ctx={},document={getElementById:k=>ctx[k]??={value:k==='zone'?'all':0,checked:true}}
vm.runInNewContext(fs.readFileSync('audit.js','utf8')+fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0],{document})
for(let f=0;f<43;f++)for(const z of ['all','head','palm.R','palm.L','ankle.R','ankle.L','pelvis']){
ctx.pick.value=f;ctx.zone.value=z;ctx.pick.onchange()
const s=ctx.grid.innerHTML
assert(!/undefined|NaN/.test(s))
assert.equal(s.match(/<circle /g).length,600)
for(let [,file] of s.matchAll(/(?:href)="([^"]+)"/g))assert(fs.existsSync(file),file)
}
console.log('43 x 7 x 8 OK')
