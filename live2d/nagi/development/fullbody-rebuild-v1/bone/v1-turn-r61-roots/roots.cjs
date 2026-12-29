const fs=require('fs'), raw=fs.readFileSync("profiles.csv","utf8").trim().split(/\r?\n/).slice(1)
const views=['front','right45','right90','right135','back','left135','left90','left45'],db=views.map(()=>new Map)
for(const line of raw){const [view,...v]=line.split(','),[x,y,...rgb]=v.map(Number);db[views.indexOf(view)].set(x+y*640,rgb)}
const tracks={short:[[18,62,16],[31,70,20],[42,85,22],[45,104,18],[44,118,15]],long:[[29,66,-4],[44,81,-8],[52,106,-10],[51,130,-6],[44,153,6]]}
const variants={high:[[10,55,10],[18,56,-3]],middle:[tracks.short[0],tracks.long[0]],low:[[27,69,19],[39,77,-6]]}
let rows=['candidate,view,group,half,x,y,r,g,b,bangs,side,back'],stats=['candidate,group,samples,hair,bangs,side,back,other']
for(const [version,bases] of Object.entries(variants))for(let g of [0,1]){
let counts=[0,0,0,0,0,0],group=g?'long':'short'
for(let a=0;a<8;a++)for(let side of [-1,1]){
let [dx,y,z]=bases[g],angle=a*Math.PI/4,x=Math.round(320+side*dx*Math.cos(angle)+z*Math.sin(angle)),c=db[a].get(x+y*640)||[0,0,0,0,0,0]
let [r,v,b,...m]=c
counts[0]++;let hair=m.some(h=>h>=128)
if(hair)counts[1]++;else counts[5]++
for(let i=0;i<3;i++)if(m[i]>=128)counts[i+2]++
rows.push([version,views[a],group,side,x,y,...c].join(','))
}
stats.push([version,group,...counts].join(','))}
fs.writeFileSync('roots.csv',rows.join('\n')+'\n');console.log(stats.join('\n'))
const lines=['view,group,half,x,y,z,green,class,layer']
for(let a=0;a<8;a++)for(const [group,path] of Object.entries(tracks))for(let side of [-1,1]){
for(let y=path[0][1];y<=path.at(-1)[1];y++){
 const j=path.findIndex(p=>p[1]>=y),p=path[Math.max(0,j-1)],q=path[j],t=(y-p[1])/(q[1]-p[1]||1),u=p[0]+(q[0]-p[0])*t,z=p[2]+(q[2]-p[2])*t
 let angle=a*Math.PI/4,x=Math.round(320+side*u*Math.cos(angle)+z*Math.sin(angle)),c=db[a].get(x+y*640)||[0,0,0,0,0,0]
 let [r,v,b,...m]=c,layer=m.map((h,i)=>h>=128?['bangs','side','back'][i]:'').filter(Boolean).join('+')
 let tone=!layer?'other':v<48?'dark':v>=82&&b>r+14?'highlight':'base'
 lines.push([views[a],group,side,x,y,z.toFixed(2),v,tone,layer||'-'].join(','))
}}
fs.writeFileSync('route.csv',lines.join('\n')+'\n')
for(const group of ['short','long'])for(let side of [-1,1]){
let l=lines.map(r=>r.split(',')).filter(r=>r[0]=='front'&&r[1]==group&&+r[2]==side)
console.log(group,side,l.filter(r=>r[7]=='highlight').map(r=>r[4]).join(' '),l.filter(r=>r[7]=='dark').map(r=>r[4]).join(' '),l.filter(r=>r[7]=='other').map(r=>r[4]).join(' '))}
if(fs.existsSync('page.tpl'))fs.writeFileSync('index.html',fs.readFileSync('page.tpl','utf8').replace('TRACKS',JSON.stringify({views,tracks,variants})))
