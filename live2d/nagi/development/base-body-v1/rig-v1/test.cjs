const fs=require('fs'),vm=require('vm'),nodes={},noop=()=>{},api=new Proxy({},{get:()=>noop})
const ctx={Option:function(t,k){this.value=k},Image:class{},document:{getElementById:id=>nodes[id]??={checked:true,selectedIndex:0,clientWidth:900,clientHeight:850,getContext:()=>api,add(o){this.value??=o.value}}},window:{},devicePixelRatio:1}
vm.runInNewContext(fs.readFileSync('points.js','utf8')+fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0]+
'for(let name of keys){$("motion").value=name;choose();for(let i=0;i<rig.preview[m].length;i++){frame(i);if(pic.src)paths.push(pic.src)}for(let i=0;i<4;i++){$("focus").selectedIndex=i;draw()}}',Object.assign(ctx,{paths:[]}))
if(ctx.paths.length!==96||!ctx.paths.every(p=>fs.existsSync(p)))throw Error('links')
const rig=require('./rig.json'),ids=new Set(rig.params.map(p=>p.id)),used=new Set()
for(let file of fs.readdirSync('motions')){
 const {Meta,Curves}=require('./motions/'+file)
 if(Curves.length!==Meta.CurveCount)throw Error(file)
 for(let {Id,Segments:s}of Curves){
 if(!ids.has(Id)||s[1]!==0||s.at(-1)!==0||s.at(-2)!==Meta.Duration)throw Error(Id)
 for(let i=2;i<s.length;i+=3)if(s[i]!==0||s[i+1]<=s[i-2]||Math.abs(s[i+2])>1.00000001)throw Error(Id)
 used.add(Id)
 }
}
console.log('96 links, 511 poses, '+used.size+' active parameters of '+ids.size)
console.log('face max px',Math.max(...fs.readFileSync('verification.csv','utf8').trim().split('\n').slice(1).map(l=>+l.split(',')[7])))
