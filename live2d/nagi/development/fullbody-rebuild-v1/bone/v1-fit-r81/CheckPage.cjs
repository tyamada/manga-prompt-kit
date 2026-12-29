const fs=require('fs'),assert=require('assert'),vm=require('vm')
const nodes={}
function getElementById(id){return nodes[id]??={selectedIndex:0,add(){},pause(){},readyState:1}}
const ctx=vm.createContext({document:{getElementById},Option:function(){}})
const html=fs.readFileSync('index.html','utf8')
vm.runInContext(html.split('<script>')[1].split('</script>')[0],ctx)
assert.equal(nodes.seek.value,72)
assert(nodes.ref.textContent.includes('N0276'))
nodes.next.onclick();assert.equal(nodes.seek.value,73)
nodes.back.onclick();assert.equal(nodes.seek.value,72)
for(let p=0;p<10;p++){
 nodes.part.selectedIndex=p
 for(let m=0;m<4;m++){
  nodes.metric.selectedIndex=m
  for(let i=0;i<169;i+=1){
   nodes.seek.value=i;nodes.seek.oninput()
   assert(!/NaN|undefined/.test(nodes.plot.innerHTML+nodes.values.innerHTML))
  }
 }
}
console.log('OK')
nodes.pre.onclick();assert.equal(nodes.seek.value,70)
nodes.post.onclick();assert.equal(nodes.seek.value,74)
nodes.hand.onclick();assert.equal(nodes.seek.value,72)
assert(nodes.fingers.textContent.includes('改訂81'))
