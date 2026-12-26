const fs=require('fs'),assert=require('assert')
function read(path){
 let [h,...rows]=fs.readFileSync(path+'.csv','utf8').trim().split(/\r?\n/)
 return rows.map(r=>Object.fromEntries(r.split(',').map((x,i)=>[h.split(',')[i],x===''||isNaN(x)?x:+x])))
}
const a=read('scan'),base=read('../frames'),anchors=read('../../v1-fit/anchors').filter(r=>r.motion==='turn-v3'&&r.joint==='chin'&&r.artX!==''),tips=read('../changes')
assert.equal(a.length,97)
let prev
for(const [i,r] of a.entries()){
 let f=base[i],p=tips[i],q=anchors.find(v=>v.art===r.id)
 assert(r.total===398+i&&r.total===f.total&&r.id===f.id&&r.total===p.total)
 assert(fs.existsSync('frames/'+r.total+'.png'))
 assert(Math.abs(r.offset)<=1)
 for(let k of ['headStep','fringe','jawMAE','templeR','templeL','longR','longL','backR','backL'])r[k]=f[k]
 for(let k of ['cheek','lower','inner','outer','width'])for(let s of ['L','R'])r[k+s]=r[k+s+'Model']-r[k+s+'Art']
 const round=x=>+x.toFixed(3)
 Object.assign(r,{chinX:p.tipX,chinY:p.tipY,refX:q.artX,refY:q.artY,dx:round(p.tipX-q.artX),dy:round(p.tipY-q.artY),dist:round(Math.hypot(p.tipX-q.artX,p.tipY-q.artY)),chinStep:prev?round(Math.hypot(p.tipX-prev.tipX,p.tipY-prev.tipY)):''})
 prev=p
}
const exact=a.filter(r=>!r.offset);assert.equal(exact.length,35)
let report=['metric,mean,absMean,peakTime,peak,offset,exactAbsMean,exactPeakTime,exactPeak']
for(let k of Object.keys(a[1]).filter(k=>!/Art|Model/.test(k)).slice(4)){
 const sample=g=>g.filter(r=>r[k]!=='')
 const mean=(g,abs)=>+(sample(g).reduce((s,r)=>s+(abs?Math.abs(r[k]):r[k]),0)/sample(g).length).toFixed(3)
 const peak=g=>sample(g).sort((x,y)=>Math.abs(y[k])-Math.abs(x[k]))[0]
 let p=peak(a),q=peak(exact)
 report.push([k,mean(a,false),mean(a,true),p.seconds,p[k],p.offset,mean(exact,true),q.seconds,q[k]].join(','))
}
fs.writeFileSync('summary.csv',report.join('\n')+'\n')
fs.writeFileSync('all.csv',[Object.keys(a[0]),...a.map(Object.values)].join('\n')+'\n')
fs.writeFileSync('data.js','const rows='+JSON.stringify(a)+';\n')
const old=read('../../v1-turn-r9/contours/all')
const fields=['faceMismatch','jawMismatch','bangMismatch','shortLMismatch','shortRMismatch','longLMismatch','longRMismatch','backLMismatch','backRMismatch','cheekL','cheekR','lowerL','lowerR','dx','dist','innerL','innerR','widthL','widthR','outerL','outerR','headStep','chinStep','backLStep']
const result=['metric,meanAbs9,meanAbs10,exactAbs9,exactAbs10,better,worse,peak9,peak10']
for(const k of fields){
 const avg=(r,exact=false)=>{const v=r.filter(q=>q[k]!==''&&(!exact||!q.offset));return (v.reduce((s,q)=>s+Math.abs(q[k]),0)/v.length).toFixed(3)}
 const peak=r=>Math.max(...r.map(x=>Math.abs(x[k])))
 let diff=a.map((x,i)=>Math.abs(x[k])-Math.abs(old[i][k]))
 result.push([k,avg(old),avg(a),avg(old,true),avg(a,true),diff.filter(x=>x<0).length,diff.filter(x=>x>0).length,peak(old),peak(a)].join(','))
}
fs.writeFileSync('comparison.csv',result.join('\n')+'\n')
console.log(result.join('\n'))
