const fs=require('fs')
const lines=['version,motion,frame,palmSpanCm,tipSpacingMinCm,overlapPairs,forwardPalmCm,forwardMiddleCm,indexBendDeg,middleBendDeg,ringBendDeg,littleBendDeg']
const sub=(a,b)=>a.map((x,i)=>x-b[i]),len=v=>Math.hypot(...v),flat=v=>[v[0],v[2]]
const bend=(a,b)=>180/Math.PI*Math.acos(Math.min(1,a.reduce((s,x,i)=>s+x*b[i],0)/len(a)/len(b)))
for(let v of [4,5]){
 const {names,out}=require(v===4?'../motion-v4/frames.json':'./frames.json')
 for(let [m,l,h] of [['wave',31,64],['explain',14,36]])for(let f=l;f<=h;f++){
 const p=n=>out[m][f].slice(11+names.indexOf(n+'.R')*3,14+names.indexOf(n+'.R')*3)
 let fingers=['Thumb','Index','Middle','Ring','Little'],tips=fingers.map(k=>flat(p(k+'Tip')))
 let widths=fingers.map(k=>k==='Thumb'?.87:k==='Little'?.60:.735)
 let min=Infinity,overlap=0
 for(let i=0;i<5;i++)for(let j=i+1;j<5;j++){
 let close=false
 for(let a=0;a<=10;a++)for(let b=0;b<=10;b++){
 const near=(k,x)=>flat(p(fingers[k]+'Mid')).map((y,i)=>y+(tips[k][i]-y)*x/10)
 if(len(sub(near(i,a),near(j,b)))<(widths[i]+widths[j])*.9)close=true
 }
 overlap+=Number(close)
 min=Math.min(min,len(sub(tips[i],tips[j])))
 }
 const angles=fingers.slice(1).map(k=>bend(sub(p(k+'Mid'),p(k+'Base')),sub(p(k+'Tip'),p(k+'End'))))
 let row=[v,m,f,len(flat(sub(p('IndexBase'),p('LittleBase')))),min,overlap,...['Palm','MiddleTip'].map(k=>p('Wrist')[1]-p(k)[1]),...angles]
 lines.push(row.join(','))
 if(f===(m==='wave'?41:25))console.log(row.map(x=>typeof x==='number'?+x.toFixed(2):x).join(' '))
 }
}
fs.writeFileSync('fingers.csv',lines.join('\n')+'\n')
