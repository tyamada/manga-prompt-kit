const fs=require('node:fs')
const [h,...lines]=fs.readFileSync('audit/tufts.csv','utf8').trim().split(/\r?\n/)
const rows=lines.map(s=>Object.fromEntries(s.split(',').map((x,i)=>[h.split(',')[i],isNaN(+x)?x:+x])))
const report=['strand,rev,sec,offset,previousWidthDelta,bottomDelta,maskChange,earSkinCovered,earSkinDelta']
for(const strand of ['ear','cheek'])for(const rev of [58,59]){
 const a=rows.filter(x=>x.rev===rev&&x.strand===strand)
 let maxW=0,maxY=0,maxDiff=0,sum=0,total=0,peak=0
 for(const [i,x] of a.entries()){
 const b=a[i-1],ok=x.rows&&b?.rows
 const w=ok?x.width-b.width:null,y=ok?x.bottomY-b.bottomY:null
 report.push([strand,rev,x.sec,x.offset,w?.toFixed(5),y,x.change,x.earSkinCovered,i?x.earSkinCovered-b.earSkinCovered:null].join(','))
 if(ok){maxW=Math.max(maxW,Math.abs(w));maxY=Math.max(maxY,Math.abs(y))}
 maxDiff=Math.max(maxDiff,x.change)
 if(!x.offset)sum+=x.earSkinCovered
 total+=x.earSkinCovered
 if(x.earSkinCovered>a[peak].earSkinCovered)peak=i
 }
 console.log(strand,rev,maxW,maxY,maxDiff,sum,total,peak/60,a[peak].earSkinCovered)
}
fs.writeFileSync('audit/transitions.csv',report.join('\n')+'\n')
