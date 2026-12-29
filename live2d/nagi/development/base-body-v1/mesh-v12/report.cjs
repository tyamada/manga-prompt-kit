const fs=require('fs')
const rows=fs.readFileSync('frames.csv','utf8').trim().split(/\r?\n/).slice(2).map(r=>r.split(',').map((v,i)=>i?Number(v):v))
if(rows.length!==511)throw Error(rows.length)
for(let m of new Set(rows.map(r=>r[0]))){
 const group=rows.filter(r=>r[0]==m)
 if(group.some((r,i)=>r[1]!==i||r[9]||r.some(Number.isNaN)))throw Error(m)
 let peak=i=>group.reduce((a,b)=>a[i]>=b[i]?a:b)
 console.log(m,group.length,'maxRemainingFrame,values',peak(3).slice(1),'overlap,added,change',...[6,7,10].map(i=>peak(i)[i]),'worse',group.filter(r=>r[3]>r[2]).length,'edges',group.at(-1)[3])
}
const base=fs.readFileSync('../mesh-v11/frames.csv','utf8').trim().split(/\r?\n/).slice(2).map(r=>r.split(',').map((v,i)=>i?Number(v):v))
let table=['motion,frame,holesV11,holesV12,overlapV11,overlapV12,addedV11,addedV12,maskChangeV11,maskChangeV12']
for(const [i,r] of rows.entries()){
 const b=base[i];if(b[0]!=r[0]||b[1]!=r[1])throw Error(i)
 table.push([r[0],r[1],...[3,6,7,10].flatMap(k=>[b[k],r[k]])].join(','))
}
fs.writeFileSync('change.csv',table.join('\n')+'\n')
for(let m of new Set(rows.map(r=>r[0]))){
 const group=rows.filter(r=>r[0]==m),before=base.filter(r=>r[0]==m)
 const stats=k=>[group.filter((r,i)=>r[k]<before[i][k]).length,group.filter((r,i)=>r[k]>before[i][k]).length,...[before,group].map(g=>Math.round(g.reduce((sum,r)=>sum+r[k],0)/g.length))]
 console.log(m,'gap',stats(3),'overlap',stats(6),'fill',stats(7),'largest small',Math.max(...group.map(r=>r[13])))
}
const poses=fs.readFileSync(process.argv[2]+'/poses.txt','utf8').trim().split(/\r?\n/)
const ids=poses.shift().split(' '),clamp=x=>Math.max(0,Math.min(1,x))
let n=0,d=0
for(let [i,line] of poses.entries()){
 if(base[i][14]>.01&&base[i][15]>.01)n++
 const row=rows[i]
 if(row[14]>.01&&row[15]>.01)d++
 if(Math.abs(row[14]+row[15]-1)>.001)throw Error(line)
}
console.log('both >1%',n,d)
const art=fs.readFileSync('art.csv','utf8').trim().split(/\r?\n/).slice(1).map(r=>r.split(',').map((v,i)=>i?Number(v):v))
if(art.length!==96)throw Error('missing art')
const lines=['','## コマ別検査の集計','','表は動画の順。各面積はコマ当たりの平均画素数を四捨五入した。右端は内部候補の面積をv11と比べたコマ数。','','|動作|コマ数|内部候補 v11→v12|本体重なり v11→v12|追加被覆 v11→v12|減少／増加|','|---|---:|---:|---:|---:|---:|']
const refs=['','|動作|正面原画数|全身領域の不一致 v11→v12（画素）|RGB差 v11→v12|','|---|---:|---:|---:|']
for(let [key,label] of Object.entries({wave:'あいさつ',explain:'説明',bow:'お礼',shift:'左右の重心移動',turn:'顔の左右往復',mouth:'口の開閉'})){
 const filter=g=>g.filter(r=>r[0]===key)
 const old=filter(base),now=filter(rows),pics=filter(art)
 const avg=(g,k,p=0)=>(g.reduce((sum,r)=>sum+r[k],0)/g.length).toFixed(p)
 let delta=now.map((r,i)=>r[3]-old[i][3])
 lines.push('|'+[label,now.length,...[3,6,7].map(k=>avg(old,k)+'→'+avg(now,k)),delta.filter(v=>v<0).length+'／'+delta.filter(v=>v>0).length].join('|')+'|')
 refs.push('|'+[label,pics.length,avg(pics,2)+'→'+avg(pics,3),avg(pics,4,2)+'→'+avg(pics,5,2)].join('|')+'|')
}
console.log([...lines,...refs].join('\n'))
fs.writeFileSync(process.argv[2]+'/stats.md',[...lines,...refs].join('\n')+'\n')
const previous10=fs.readFileSync('../mesh-v10/frames.csv','utf8').trim().split(/\r?\n/).filter(r=>r.startsWith('turn,')).map(r=>Number(r.split(',')[3]))
const turn11=base.filter(r=>r[0]==='turn'),turn12=rows.filter(r=>r[0]==='turn')
if(previous10.length!==97 || turn11.length!==97 || turn12.length!==97)throw Error('turn frames')
const gaps=turn12.map((r,i)=>[i,previous10[i],turn11[i][3],r[3],Number(turn11[i][3]>previous10[i])].join(','))
fs.writeFileSync('turn-gaps.csv',['frame,v10,v11,v12,increasedAtV11',...gaps].join('\n')+'\n')
