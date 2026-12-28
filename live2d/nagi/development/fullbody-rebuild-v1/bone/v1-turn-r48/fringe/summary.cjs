const fs=require('fs')
function read(name){const [h,...r]=fs.readFileSync(name+'.csv','utf8').trim().split(/\r?\n/);return r.map(row=>Object.fromEntries(row.split(',').map((x,i)=>[h.split(',')[i],isNaN(+x)?x:+x])))}
const rows=[],avg=s=>s.length?(s.reduce((n,x)=>n+x,0)/s.length).toFixed(3):'-'
const all=[47,48].map(r=>read('../../v1-turn-r'+r+'/fringe/contours'))
const W=[47,48].map(r=>read('../../v1-turn-r'+r+'/fringe/locks'))
for(let i=0;i<2;i++){
 const a=all[i],l=W[i];if(a.length!==193||l.length!==1158)throw Error()
 for(let r of a)if(all[0][r.half].ref!==r.ref)throw Error()
 for(let zone of ['all','leftOuter','leftInner','main','right']){
 let raw='raw_'+zone,t='step_'+zone
 let tests=[a.filter(r=>!r.offsetFrames),a.filter(r=>r.half%2===0),a.filter(r=>r.half%2)]
 let temp=a.slice(1).map(r=>r[t]).sort((x,y)=>x-y)
 let v=[47+i,zone,...tests.map(q=>avg(q.map(r=>r[raw]))),avg(temp),temp[182],temp.at(-1),...tests.map(q=>q.filter(r=>r[raw]<all[0][r.half][raw]).length)]
 console.log(v.join(' '));rows.push(v)
 }
 for(let s of ['leftOuter','leftInner','right']){
 let b=l.filter(x=>x.level===254&&x.lock===s&&x.artWidth&&!x.offsetFrames),c=b.filter(x=>x.modelWidth)
 console.log(s,b.length,c.length,avg(c.map(x=>x.artWidth)),avg(c.map(x=>x.modelWidth)),avg(c.map(x=>Math.abs(x.artWidth-x.modelWidth))))}
 console.log('peaks',a.slice().sort((x,y)=>y.raw_all-x.raw_all).slice(0,5).map(x=>x.half+'='+x.raw_all))
}
fs.writeFileSync('summary.csv',['rev,region,exactMean,integerMean,halfMean,stepMean,stepP95,stepMax,improvedExact,improvedInteger,improvedHalf',...rows.map(x=>x.join(','))].join('\n')+'\n')
for(let k of [28,46,64,66,67,100,144,163,188,190]) console.log(k,...all.map(a=>a[k].raw_all),all[1][k].dx)
let e=read('exposure')
console.log('exposure',Object.keys(e[0]).slice(4).map(k=>e.reduce((n,r)=>n+r[k],0)))
