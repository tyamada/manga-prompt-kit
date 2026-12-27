const fs=require('fs'),vm=require('vm'),assert=require('assert')
const elements={},get=k=>elements[k]??={children:[],classList:{toggle(){}},appendChild(b){this.children.push(b)},setAttribute(){}}
const ctx={document:{body:get('body'),querySelector:get,querySelectorAll:()=>[],createElement:()=>({setAttribute(){}})}}
vm.runInNewContext(fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0],ctx)
let paths=new Set()
for(let i=0;i<8;i++){
 ctx.show(i)
 for(let m of get('main').innerHTML.matchAll(/src="([^"]+)"/g)){
  let path=m[1],p=fs.readFileSync(path)
  assert(p.readUInt32BE(16)===640&&p.readUInt32BE(20)===1024&&p[25]===6)
  paths.add(path)
 }
}
assert(paths.size===32)
console.log('PASS',paths.size)
