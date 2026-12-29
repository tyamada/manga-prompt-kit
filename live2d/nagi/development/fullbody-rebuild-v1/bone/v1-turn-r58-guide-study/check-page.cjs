const fs=require('node:fs')
const elements={}
const document={getElementById:id=>elements[id]??={add(){},append(){},setAttribute(){},value:id==='frame'?46:0,checked:true},createElement:()=>({}),querySelectorAll:()=>[]}
function Option(){}
const page=fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0]
eval(['samples.js','guide.js'].map(s=>fs.readFileSync(s,'utf8')).join('\n')+'\n'+page+`
for(const id of Object.keys(scans)){
 sel.value=id;reset()
 for(const k of [0,28,46,144,192])for(const n of [3,5]){
  frame.value=k;el('number').value=n;draw()
  if(/NaN|undefined|Infinity/.test(el('view').innerHTML)||el('view').innerHTML.split('<path').length!==n+2)throw Error(id)
 }
}
console.log('240 SVG outputs OK')
`)
