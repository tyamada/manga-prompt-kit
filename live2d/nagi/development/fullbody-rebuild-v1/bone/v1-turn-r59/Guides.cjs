const fs=require('fs'),assert=require('assert/strict')
const csv=f=>fs.readFileSync(f,'utf8').trim().split(/\r?\n/).slice(1).map(s=>s.split(','))
const data=csv('guides.csv')
let svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 730" width="920" height="730" font-family="Meiryo,sans-serif" fill="#ecf2fd"><rect width="920" height="730" fill="#162235"/><text x="38" y="44" font-size="24">瀬尾凪　短い横髪の代表毛　改訂59</text><text x="38" y="81" font-size="16">白　輪郭　　青緑　両端の毛　　金　中央の毛　　紫　内側の毛　　　横方向を4倍に拡大</text>'
for(let j=0;j<2;j++){
 const ear=!j,x=ear?142:530
 const set=data.filter(r=>r[0]===(ear?'ear':'cheek'))
 assert.equal(set.length,ear?189:229)
 const ids=ear?[2,3,5,7,8]:[2,3,4,5,6,7,8]
 for(const row of set)for(let k=1;k<ids.length;k++)assert(+row[ids[k]]>=+row[ids[k-1]])
 const path=i=>set.map(r=>(x+36*r[i])+','+(164+9*r[1]))
 svg+='<text x="'+(x-14)+'" y="132" font-size="20">'+(ear?'耳側　3本':'頬側　5本')+'</text>'
 svg+='<polygon points="'+[...path(2),...path(8).reverse()].join(' ')+'" fill="#3f4665" stroke="#ebf4ff" stroke-width="2"/>'
 for(let i of ids.slice(1,-1))svg+='<polyline points="'+path(i).join(' ')+'" fill="none" stroke="'+(i===5?'#ffcd62':i===3||i===7?'#45e2cb':'#cba6ff')+'" stroke-width="2"/>'
}
fs.writeFileSync('guides.svg',svg+'</svg>\n')
if(fs.existsSync('audit/paired.csv')){
 const rows=csv('audit/paired.csv')
 assert.equal(rows.length,386)
 for(const id of ['ear','cheek'])for(const exact of [true,false]){
 const r=rows.filter(a=>a[4]===id&&(+a[3]===0)===exact),n=r.reduce((s,a)=>s+(+a[5]),0)
 console.log(id,exact,r.length,n,...[6,7,8,9,10,11].map(i=>(r.reduce((s,a)=>s+a[i]*a[5],0)/n).toFixed(4)))
 }}
