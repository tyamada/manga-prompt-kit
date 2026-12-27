const fs=require('fs'),assert=require('assert'),vm=require('vm'),nodes={},get=id=>nodes[id]??={value:0},ctx={document:{getElementById:get}}
vm.runInNewContext(fs.readFileSync('data.js','utf8')+fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0],ctx)
for(let i=0;i<=96;i++)for(let marks of [true,false]){
 get('marks').checked=marks;ctx.show(i);assert.equal(get('bar').value,i)
 for(let id of ['idle','ref'])assert(fs.existsSync(get(id).src))
}
for(let j=0;j<17;j++)for(let k of vm.runInNewContext('Object.keys(keys)',ctx)){
 get('part').value=j;get('metric').value=k;ctx.show(23);assert(!/NaN|undefined/.test(get('chart').innerHTML+get('rows').innerHTML))
}
get('only').checked=true;ctx.show(0);let count=1;while(get('bar').value<96&&count<99){ctx.step(1);count++}assert.equal(count,35)
console.log('PASS 97, 35, 17 x 7')
