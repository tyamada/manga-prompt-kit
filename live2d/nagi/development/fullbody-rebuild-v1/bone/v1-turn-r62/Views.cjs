const fs=require('fs'),assert=require('assert')
const views=['front','right45','right90','right135','back','left135','left90','left45']
const labels=['正面','右前45°','右側面','右後ろ45°','後ろ','左後ろ45°','左側面','左前45°']
const read=f=>fs.readFileSync(f,'utf8').trim().split(/\r?\n/).slice(1).map(r=>r.split(','))
const db=new Map(read('../v1-turn-r61-roots/profiles.csv').map(([v,x,y,...a])=>[[v,x,y].join(),a.slice(3).map(Number)]))
const bones=read('audit/bones.csv'),warp=read('audit/warp.csv')
const lengths=new Map, curves=new Map, factor=930/169
let maxErr=0
for(const [k,id,j,x,y,z,len] of bones){
 const key=id+j
 if(+k===0)lengths.set(key,+len)
 maxErr=Math.max(maxErr,Math.abs(lengths.get(key)-len))
 if(+k===0)curves.set(id,[...curves.get(id)||[],[320-x*factor,981-y*factor,z*factor]])
}
assert(maxErr<1e-9&&bones.length===193*22&&warp.length===193*68)
console.log('cm',maxErr)
let html='<!doctype html><html lang="ja"><meta charset="utf-8"><title>横髪の根元と待機原画｜改訂62</title><style>body{background:#18202e;color:white;font:16px sans-serif;margin:3%}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(310px,1fr));gap:1em}svg{width:100%;background:#e5edf5;border-radius:10px}input:not(:checked)~main g{display:none}</style><h1>瀬尾凪　横髪の根元と待機原画</h1><p>改訂62　青緑は短い横髪、橙は長い横髪。点線は髪に隠れる部分を含む補助骨の投影で、赤点は髪層の外。前後の遮蔽は省略。</p><input id="toggle" type="checkbox" checked><label for="toggle">補助骨を重ねる</label><main>'
let data=['view,lock,row,x,y,bangs,side,back,inside'],roots=0,miss=0
views.forEach((view,i)=>{
const angle=i*Math.PI/4
html+='<article><h2>'+labels[i]+'</h2><svg viewBox="235 38 170 155"><image href="../../artwork/N0278/hair-8views-v14/stack/'+view+'.png" width="640" height="1024"/><g>'
for(const [id,points] of curves){
const color=id.startsWith('Short')?'#00e6d1':'#ffaf32'
let path=[],dots=''
for(const [k,name,j,sx,sy,width] of warp){
 if(name!==id||+k)continue
 let y=(+sy+90)/3,l=1
 while(l<points.length-1&&points[l][1]<y)l++
 const a=points[l-1],b=points[l],z=a[2]+(b[2]-a[2])*(y-a[1])/(b[1]-a[1])
 const x=320+(sx-390)/3*Math.cos(angle)+z*Math.sin(angle)
 const alpha=db.get([view,Math.round(x),Math.round(y)].join())||[0,0,0]
 const ok=Math.max(...alpha)>=128
 if(!+j&&ok)roots++
 if(!ok)miss++
 data.push([view,id,j,x.toFixed(2),y.toFixed(2),...alpha,+ok].join())
 path.push(x+','+y)
 if(!ok||!+j)dots+='<circle cx="'+x+'" cy="'+y+'" r="'+(+j?1.3:2.2)+'" fill="'+(ok?color:'#ff3157')+'"/>'
}
html+='<polyline stroke="'+color+'" stroke-width="1.1" stroke-dasharray="2 0.7" fill="none" points="'+path.join(' ')+'"/>'+dots
}
html+='</g></svg></article>'
})
console.log('root hits',roots,'miss',miss)
assert(roots===32&&data.length===545)
fs.writeFileSync('views.html',html+'</main></html>\n')
fs.writeFileSync('audit/views.csv',data.join('\n')+'\n')
