const vm=require('vm'),fs=require('fs'),assert=require('assert')
let controls={}
const document={getElementById:key=>controls[key]??={children:[],append(x){this.children.push(x)}},createElement:()=>({})}
const source=fs.readFileSync('data.js','utf8')+'\n'+fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0]
const ctx=vm.createContext({document})
vm.runInContext(source,ctx)
const files=new Set()
for(const b of controls.nav.children){
 b.onclick()
 for(let i=0;i<controls.time.innerHTML.match(/<option/g).length;i++){
 controls.time.value=i;controls.bone.checked=controls.seam.checked=true;controls.time.onchange()
 const html=controls.gallery.innerHTML
 assert.equal(html.match(/<circle/g).length,8*124)
 for(let [,p] of html.matchAll(/<image href="([^"]+)"/g)){assert(fs.existsSync(p));files.add(p)}
 }}
assert.equal(files.size,344);console.log(files.size)
