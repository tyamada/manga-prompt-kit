const fs=require('fs')
function read(file){
 const r=fs.readFileSync(file,'utf8').trim().split(/\r?\n/),fields=r.shift().split(',')
 return r.map(l=>Object.fromEntries(l.split(',').map((s,i)=>[fields[i],s])))
}
const art=read('../v1-turn-r13/hair-art/frames.csv'),ref=read('frames.csv'),a=read('../v1-turn-r35/hair35.csv'),b=read('hair36.csv')
const id=r=>[r.frame,r.part,r.y].join('/'),index=rows=>new Map(rows.map(r=>[id(r),r])),A=index(a),B=index(b),R=index(art)
const values=['edge','x','width','ink','shade']
const results=['frame,time,art,offset,part,y,'+values.flatMap(v=>['art_'+v,'r35_'+v,'r36_'+v]).join(',')],summary={}
for(const current of b){
 const i=+current.frame,f=ref[i],j=i+Number(f.offset)
 const orig=R.get([j,current.part,current.y].join('/')),prev=A.get(id(current))
 if(!orig||orig.id!==f.id||!prev)throw Error([i,j,f.id,orig?.id].join(' '))
 results.push([i,f.seconds,f.id,f.offset,current.part,current.y,...values.flatMap(k=>[orig[k],prev[k],current[k]])].join(','))
 if(j===i)for(const k of values){
 const ns=[orig,prev,current].map(v=>v[k]===''?NaN:+v[k]);if(!ns.every(Number.isFinite))continue
 const key=[current.part,current.y,k].join(',')
 const arr=summary[key]??=[0,0,0];arr[0]++;arr[1]+=Math.abs(ns[0]-ns[1]);arr[2]+=Math.abs(ns[0]-ns[2])
 }
}
fs.writeFileSync('sections.csv',results.join('\n')+'\n')
fs.writeFileSync('sections-summary.csv','part,y,metric,n,r35_error,r36_error\n'+Object.entries(summary).map(([k,[n,p,q]])=>[k,n,(p/n).toFixed(3),(q/n).toFixed(3)].join(',')).join('\n')+'\n')
