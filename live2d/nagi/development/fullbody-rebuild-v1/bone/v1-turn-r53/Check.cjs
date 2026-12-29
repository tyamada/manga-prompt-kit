const fs=require('node:fs')
function table(f,n){
 const [h,...r]=fs.readFileSync(f+'.csv','utf8').trim().split(/\r?\n/)
 if(r.length!==n)throw Error(f+' '+r.length)
 const cols=h.split(',')
 if(new Set(cols).size!==cols.length)throw Error(f+' header')
 return r.map(line=>{
 let row=line.split(',')
 if(row.length!==cols.length||row.some(v=>v==='NaN'||v==='Infinity'))throw Error(f+' '+line)
 return Object.fromEntries(cols.map((k,i)=>[k,row[i]!==''&&Number.isFinite(+row[i])?+row[i]:row[i]]))
 })
}
const reports=[['guard',663],['between',3962],['validation',567],['full-height',97],['texture-check',1102],['parts',132],['bend',570],['overall',193],['locks',8492],['brightness',8492],['audit/height',18],['audit/ranges',18],['audit/track',3438],['audit/length',4246],['audit/silhouette',4246],['audit/boundary',1158],['audit/central',193],['audit/adjacent',378]]
const data=Object.fromEntries(reports.map(([f,n])=>[f,table(f,n)]))
for(let [f,keys] of [['validation',['rigDifferences','visibleFlips','maxAlphaDelta']],['guard',['unplannedChanges','drawOrderInversions']],['between',['visibleFlips']]])for(let k of keys)if(data[f].some(r=>r[k]!==0))throw Error(f+' '+k)
if(data.validation.filter(r=>r.idlePixelDiff===0).length!==56||data['full-height'].some(r=>r.y52!==r.y53||r.y53!==46))throw Error('idle')
for(let f of fs.readdirSync('viewer'))if(!['Nagi.moc3','detail.png'].includes(f)&&!fs.readFileSync('viewer/'+f).equals(fs.readFileSync('../v1-turn-r52/viewer/'+f)))throw Error(f)
console.log('PASS',reports.length,'tables',Math.max(...data.validation.map(v=>v.maxVertexDeltaPx)),Math.max(...data['full-height'].map(v=>v.alphaMaskDifference)))
for(let f of ['natural','half-natural','long-gaps','half-long']){
 const rows=table(f,f.startsWith('half')?192:194)
 console.log(f,...['clusters','lostClusters','fullyCovered','stillAllLight'].map(k=>rows.reduce((s,x)=>s+x[k],0)))
}
for(let f of ['index.html','audit/index.html','README.md']){
 for(let m of fs.readFileSync(f,'utf8').matchAll(/(?:href="|src="|\]\()([^")]+)[")]/g)){
 if(!fs.existsSync(require('path').join(require('path').dirname(f),m[1])))throw Error(m[1])
 }}
