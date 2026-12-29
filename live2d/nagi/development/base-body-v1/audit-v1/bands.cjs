const fs=require('fs'),z=require('zlib'),{plans,views}=require('../motion-v1/draw.cjs')
const W=640,H=1024,N=W*H
const png=Function('fs','z','N','H','W',fs.readFileSync('measure.cjs','utf8').split('function png')[1].split('const W=')[0].replace('(path){','const abs=Math.abs;return function(path){'))(fs,z,N,H,W)
const rows=['view,side,ankleBandY,kneeBandY,sleeveTopY,sleeveEndY']
for(let i=0;i<8;i++){
let {mask,col}=png(i?'../idle-v1/'+views[i]+'.png':'../front-v1/idle.png')
for(const [side,b] of [['R',6],['L',18]]){
let ar=[[],[],[]]
for(let y=0;y<1024;y++){
 let a=[0,0,0]
 for(let x=0;x<640;x++){let c=col[y*640+x]
 if(y>610&&y<760&&c===b+1)a[0]++
 if(y>730&&y<950&&c===b+1)a[1]++
 if(y>210&&y<380&&c===b+3)a[2]++}
 a.forEach((v,k)=>{if(v>=6)ar[k].push(y)})
}
rows.push([views[i],side,ar[1].at(-1),ar[0][0],ar[2][0],ar[2].at(-1)].join(','))
}}
fs.writeFileSync('idle-bands.csv',rows.join('\n')+'\n')
