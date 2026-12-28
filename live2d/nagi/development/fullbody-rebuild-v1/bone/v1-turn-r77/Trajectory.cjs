const fs=require('fs'),assert=require('assert/strict')
function read(path){
  const [header,...rows]=fs.readFileSync(path+'.csv','utf8').trim().split(/\r?\n/)
  const keys=header.split(',')
  return rows.map(row=>Object.fromEntries(row.split(',').map((v,i)=>[keys[i],isNaN(+v)?v:+v])))
}
const old=read('../v1-turn-r76/lines'), now=read('lines'),local=read('local'),compare=read('compare')
const keys=now.filter(q=>q.offset===0).map(q=>q.k)
assert.equal(keys.length,35)
const fields=['x','y','w460','w474','chinBottom']
const result=[['k','seconds','ref','leftKey','rightKey',...fields.flatMap(f=>['artLinear','r76','r77','step76','step77'].map(t=>t+'_'+f))]]
for(let k=0;k<193;k++){
  const l=keys.filter(x=>x<=k).pop(),r=keys.find(x=>x>=k)
  const row=[k,(k/60).toFixed(4),now[k].id,l,r]
  for(const f of fields){
    const a=now[l]['art'+f],b=now[r]['art'+f],u='live'+f
    const ref=l===r?a:a+(k-l)*(b-a)/(r-l)
    row.push(+ref.toFixed(3),old[k][u],now[k][u],...[old,now].map(q=>k?q[k][u]-q[k-1][u]:0))
  }
  result.push(row)
  assert.equal(old[k].id,now[k].id)
  assert.equal(local[3*k+1].version,77)
  assert.equal(compare[2*k+1].version,77)
}
fs.writeFileSync('trajectory.csv',result.map(row=>row.join(',')).join('\n')+'\n')
const mean=v=>+(v.reduce((a,b)=>a+b)/v.length).toFixed(3)
for(const [start,end,f] of [[124,128,'y'],[128,134,'y'],[150,156,'y'],[188,192,'y'],[112,118,'y'],[112,118,'x'],[64,70,'y'],[64,70,'x'],[160,166,'y'],[160,166,'x'],[125,135,'y'],[125,135,'x'],[126,158,'w474'],[126,158,'w460']]){
  const j=result[0].indexOf('artLinear_'+f),z=result.slice(start+1,end+2)
  console.log(f,start,end,...[1,2].map(i=>({mae:mean(z.map(row=>Math.abs(row[j]-row[j+i]))),peak:Math.max(...z.map(row=>Math.abs(row[j+2+i])))})))
}
for(const [start,end,f] of [[28,38,'earStep'],[28,38,'earSkinError'],[187,192,'jawStep'],[125,135,'partStep']]){
  console.log(f,...[0,1].map(i=>{const z=local.filter((q,j)=>j%3===i&&q.k>=start&&q.k<=end).map(q=>q[f]);return [mean(z),Math.max(...z)]}))
}
