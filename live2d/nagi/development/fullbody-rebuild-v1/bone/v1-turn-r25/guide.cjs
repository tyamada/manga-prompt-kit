const fs=require('fs')
function csv(f){let [h,...r]=fs.readFileSync(f+'.csv','utf8').trim().split(/\r?\n/);return r.map(l=>Object.fromEntries(l.split(',').map((v,j)=>[h.split(',')[j],v===''||isNaN(v)?v:+v])))}
const art=csv('../v1-turn-r13/hair-art/frames').filter(r=>r.offset===0),model=csv('../v1-turn-r15/hair15')
const labels=['shortL','shortR','longL','longR','front','backL','backR','mantleL','mantleR']
let out=[['frame','part','dx','dw','dy','tip']]
for(let i=0;i<=96;i++)for(let p of labels){
 let at=r=>r.part===p&&[84,105,240,275,165].includes(r.y)
 let ref=art.filter(at),old=model.filter(at)
 function diff(k,limit,blur=21){
  let sum=0,n=0
  for(let a of ref){
   let m=old[a.frame];if(a[k]===''||m[k]===''||k==='width'&&p.startsWith('short')&&m[k]>18)continue
   let w=Math.exp(-((a.frame-i)**2)/blur)
   sum+=w*Math.max(-limit,Math.min(limit,a[k]-m[k]));n+=w
  }
  return +(sum/Math.max(.45,n)).toFixed(4)
 }
 out.push([i,p,diff(p==='front'||p.startsWith('long')?'x':'edge',p.startsWith('short')?16:8,p.startsWith('back')?39:19),diff('width',4),diff('tipY',10),diff('tipX',14)])
}
fs.writeFileSync('guides.csv',out.join('\n')+'\n')
