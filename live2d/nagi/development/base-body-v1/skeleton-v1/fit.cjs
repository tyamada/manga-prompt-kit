const fs=require('fs'),write=(f,s)=>fs.writeFileSync(f,s+'\n')
const views='front right45 right90 right135 back left135 left90 left45'.split(' ').map((name,i)=>{
 const a=i*Math.PI/4,b=[1530,1533,1524,1525,1524,1524,1524,1531][i],t=[87,86,83,84,81,82,84,83][i]
 return {name,deg:i*45,c:Math.cos(a),s:Math.sin(a),x:[496,489,483,484,495,489,492,484][i],b,t,k:(b-t)/169,w:i%2?.18:i===0?2:1}
})
// Paired image landmarks in wearer's R,L order. Zero denotes occlusion.
let obs={},j={}
function point(n,parent,p,type='inferred'){j[n]={parent,p,type}}
function fit(n,parent,y,x,paired=true,type='estimated'){
 let aa=0,ab=0,bb=0,au=0,bu=0,h=0,w=0
 views.forEach((v,i)=>{
 for(const d of paired?[-1,1]:[0]){
 let l=paired?2*i+(d+1)/2:i,u=x[l],r=Array.isArray(y)?y[l]:y
 if(!u)continue
 let a=d*v.c,b=-v.s,t=(u-v.x)/v.k,q=v.w
 aa+=q*a*a;ab+=q*a*b;bb+=q*b*b;au+=q*a*t;bu+=q*b*t;h+=q*(v.b-r)/v.k;w+=q
 obs[v.name+'-'+n+(d<0?'.R':d?'.L':'')]=[u,r]
 }})
 let X=paired?(au*bb-ab*bu)/(aa*bb-ab*ab):0,Y=(bu-X*ab)/bb
 for(const d of paired?[-1,1]:[0]){
 let suffix=d<0?'.R':d?'.L':''
 point(n+suffix,parent.replace('*',suffix),[d*X,Y,h/w],type)
 }}
point('Base',null,[0,0,86])
fit('Pelvis','Base',745,[496,489,483,484,495,489,492,484],false)
fit('Lumbar','Pelvis',646,[496,484,477,486,495,490,498,487],false)
fit('Chest','Lumbar',500,[496,500,486,498,495,485,490,480],false)
fit('Collar','Chest',375,[497,477,466,487,495,502,513,506],false)
fit('Neck','Collar',317,[497,472,465,487,495,502,514,506],false)
fit('Head','Neck',224,[497,491,490,490,495,496,500,499],false)
point('Crown','Head',[0,j.Head.p[1],169],'height')
fit('Chin','Head',[314,311,305,0,0,0,312,314],[498,529,546,0,0,0,447,450],false,'landmark')
fit('Ear','Head',230,[419,576,434,0,446,0,542,0,576,414,0,435,0,512,0,554],true,'landmark')
fit('Eye','Head',231,[462,536,0,0,552,0,0,0,0,0,0,0,0,421,0,0],true,'landmark')
fit('Shoulder','Collar',413,[383,610,394,570,461,0,566,410,608,382,576,420,0,517,407,589])
fit('Elbow','Shoulder*',603,[362,629,370,585,465,0,585,376,631,359,602,388,0,515,384,605])
fit('Wrist','Elbow*',805,[312,679,339,641,478,0,641,327,684,306,652,325,0,492,326,643])
fit('Palm','Wrist*',854,[305,686,342,650,485,0,648,327,690,300,657,316,0,485,314,646])
fit('MiddleTip','Palm*',[931,931,945,938,940,0,938,915,941,941,921,935,0,941,924,943],[305,686,348,651,487,0,645,325,690,302,660,318,0,483,316,648],true,'landmark')
fit('Hip','Pelvis',755,[435,556,435,540,480,0,540,432,560,431,540,436,0,490,438,536])
fit('Knee','Hip*',[1052,1053,1052,1050,1052,0,1053,1050,1057,1057,1045,1052,0,1052,1049,1052],[436,555,441,529,483,0,523,424,557,433,540,444,0,492,437,528],true,'seam')
fit('Ankle','Knee*',1421,[438,554,434,515,465,0,511,411,556,434,556,452,0,508,450,536])
fit('Ball','Ankle*',1502,[438,554,473,557,545,0,553,438,0,0,529,416,0,431,404,503])
fit('Heel','Ankle*',1502,[0,0,427,509,450,0,496,406,556,434,561,463,0,528,459,542])
fit('Toe','Ball*',1510,[438,554,510,597,580,0,585,463,0,0,501,390,0,392,371,468],true,'landmark')
for(let d of [-1,1]){
 let s=d<0?'.R':'.L',p=j['Palm'+s].p,m=j['MiddleTip'+s].p
 for(let [name,dx,dy,len] of [['Thumb',-19,-24,.48],['Index',-9,-13,.91],['Middle',0,0,1],['Ring',9,13,.92],['Little',16,23,.73]]){
 let prev='Palm'+s
 for(let [id,t] of [['Base',.2],['Mid',.56],['End',.8],['Tip',1]]){
 if(name=='Thumb'&&id=='End')continue
 let key=name+id+s
 if(key=='MiddleTip'+s)j[key].parent=prev
 else point(key,prev,[p[0]+(m[0]-p[0])*t+d*(dx*(.68+.32*t)-3*Math.sin(Math.PI*t))/8.54,p[1]+(m[1]-p[1])*t+dy/8.54,p[2]+(m[2]-p[2])*len*t])
 prev=key
 }}
 for(let n of ['Heel','Ball'])point(n+'Floor'+s,n+s,[...j[n+s].p.slice(0,2),0],'contact')
 for(let k of [-2,-1,1,2]){
 let b=j['Ball'+s].p,t=j['Toe'+s].p,r='Toe'+(k+3)
 point(r+'Base'+s,'Ball'+s,[b[0]+d*k*1.43,b[1]+.2*k,b[2]])
 point(r+'Tip'+s,r+'Base'+s,[t[0]+d*k*1.43,t[1]+.63*k,t[2]])
 }}
for(let [n,o] of Object.entries(j))if(o.parent)o.cm=Math.hypot(...o.p.map((x,i)=>x-j[o.parent].p[i]))
write('skeleton.json',JSON.stringify({unit:'cm',views,j},null,2))
let rows=['view,joint,parent,x,y,u,v,err_px,type,length_cm,rotated_error_cm']
for(let v of views){
 let rot=([x,y,z])=>[v.c*x-v.s*y,v.s*x+v.c*y,z]
 for(let [n,o] of Object.entries(j)){
 let r=rot(o.p),x=v.x+v.k*r[0],y=v.b-v.k*r[2],a=obs[v.name+'-'+n],p=o.parent&&rot(j[o.parent].p)
 rows.push([v.name,n,o.parent,x.toFixed(3),y.toFixed(3),...(a?[...a,Math.hypot(x-a[0],y-a[1]).toFixed(2)]:['','','']),o.type,o.cm?.toFixed(5),p?Math.abs(Math.hypot(...p.map((z,i)=>z-r[i]))-o.cm):0].join(','))
 }}
write('projection.csv',rows.join('\n'))
const data=fs.readFileSync('projection.csv','utf8').trim().split('\n').slice(1).map(r=>r.split(','))
const main=/^(Shoulder|Elbow|Wrist|Palm|Hip|Knee|Ankle)\./
let trial=[rows[0]];let report=['view,count,mean_px,max_px,worst,angle_trial_deg,shift_px,trial_mean_px,trial_max_px']
for(let v of views){
 let set=data.filter(r=>r[0]==v.name&&main.test(r[1])&&r[7])
 let a=set.map(r=>+r[7]),best=Infinity,opt
 for(let i=v.w<1?-25:0;i<=(v.w<1?25:0);i++){
 let deg=v.deg+i,t=deg*Math.PI/180
 let h=set.map(r=>{let [x,y]=j[r[1]].p;return v.x+v.k*(x*Math.cos(t)-y*Math.sin(t))-r[5]})
 let dx=v.w>=1?0:-h.reduce((a,b)=>a+b)/set.length
 let e=h.map((x,k)=>Math.hypot(x+dx,set[k][4]-set[k][6]))
 let loss=e.reduce((a,b)=>a+b*b,0)
 if(loss<best){best=loss;opt=[deg,dx,e.reduce((a,b)=>a+b)/e.length,Math.max(...e)]}
 }
 for(let r of data.filter(r=>r[0]==v.name)){
 let [x,y]=j[r[1]].p,t=opt[0]*Math.PI/180
 r[3]=(v.x+opt[1]+v.k*(x*Math.cos(t)-y*Math.sin(t))).toFixed(3)
 if(r[5])r[7]=Math.hypot(r[3]-r[5],r[4]-r[6]).toFixed(2)
 trial.push(r.join(','))
 }
 report.push([v.name,a.length,a.reduce((x,y)=>x+y)/a.length,Math.max(...a),set[a.indexOf(Math.max(...a))][1],...opt].map(x=>typeof x=='number'?+x.toFixed(2):x).join(','))
}
write('summary.csv',report.join('\n'))
write('trial.csv',trial.join('\n'))
