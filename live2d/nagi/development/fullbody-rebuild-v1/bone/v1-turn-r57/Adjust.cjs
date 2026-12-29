const fs=require('fs')
const csv=fs.readFileSync('../v1-turn-r56/curves.csv','utf8').trim().split(/\r?\n/).map(x=>x.split(','));
const ids=['ParamLockShortEar_R','ParamLockShortSide_R'];
const change={7:0.08,16:-0.08,41:-0.12,65:-0.04,67:-0.04,78:-0.04};
for(const j of [28,29])for(const [f,d] of Object.entries(change))csv[+f+1][j]=(+csv[+f+1][j]+d).toFixed(5);
fs.writeFileSync('curves.csv',csv.map(a=>a.join(',')).join('\n')+'\n');
for(const n of ['all','turn-v3']){
 const name='viewer/'+n+'.motion3.json',doc=JSON.parse(fs.readFileSync('../v1-turn-r56/'+name));
 for(const j of [28,29]){
 const s=doc.Curves.find(c=>c.Id===csv[0][j]).Segments;
 for(const f of Object.keys(change)){
 const i=1+3*(+f+(n==='all'?1:0));
 if(Math.abs(s[i-1]*30-(n==='all'?398:0)-Number(f))>0.001)throw Error('key');
 s[i]=Number(csv[+f+1][j]);}}
 fs.writeFileSync(name,JSON.stringify(doc)+'\n');
}
