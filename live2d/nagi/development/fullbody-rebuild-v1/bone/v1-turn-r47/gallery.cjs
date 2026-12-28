const fs=require('fs')
function csv(f){
 const [head,...lines]=fs.readFileSync(f+'.csv','utf8').trim().split(/\r?\n/)
 const cols=head.split(',')
 return lines.map(x=>Object.fromEntries(x.split(',').map((y,i)=>[cols[i],isNaN(+y)?y:+y])))
}
const data=csv('study'),jaw=csv('jaw')
if(data.length!==386||jaw.length!==192)throw Error('incomplete')
for(let i=0;i<=192;i++)if(!fs.existsSync('panels/'+i+'.png'))throw Error('missing '+i)
fs.writeFileSync('index.html',`<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>瀬尾凪｜改訂47</title>
<style>body{max-width:1230px;margin:3vh auto;background:#0e1b2b;color:#ecf7ff;padding:0 2%;font:16px/1.6 system-ui}h1{font-size:21px}img,input{width:100%}button{color:inherit;background:#22384c;border:0;border-radius:6px;padding:8px 13px;margin:3px;cursor:pointer}button:hover{background:#146867}output{color:#90e2ce}a{color:#90e2ce}small{color:#b8c7d4}input{accent-color:#80e1cf}</style>
<h1>瀬尾凪　顔の左右往復　／　改訂47</h1>
<img id="pic" alt="最寄りの正面原画、改訂46、改訂47">
<input type="range" id="seek" min="0" max="192" value="129" aria-label="時刻">
<button onclick="go(k-1)">← 半コマ</button><button onclick="go(k+1)">半コマ →</button>
<output id="when"></output><p id="marks">注目箇所　</p>
<div id="stats"></div>
<small>数値は改訂46 → 47。髪と肌の色が原画と入れ替わる画素数を部位別に表示。肌の差は顔全体。顎線は前後の線が離れ、中間で二重に見える候補の列数。<br>同時刻の原画がない場合は最寄りを表示。同距離なら前の原画を使用。　<a href="study.csv">全時点の測定値</a>　<a href="jaw.csv">顎線</a>　<a href="compare.mp4">動画</a></small>
<script>const a=${JSON.stringify(data)},b=${JSON.stringify(jaw)}
let k=129
function go(i){
 k=Math.max(0,Math.min(192,i));seek.value=k;pic.src='panels/'+k+'.png'
 const r=a[k*2],s=a[k*2+1]
 when.textContent=(k/60).toFixed(3)+' 秒　'+(k/2)+' / 96　'+(r.offsetFrames?'参照原画 '+(r.offsetFrames>0?'+':'')+r.offsetFrames+' コマ':'同時刻原画')
 stats.textContent=['前髪','左の横髪','右の横髪','肌の差'].map((x,j)=>{let f=['bangsDiff','leftDiff','rightDiff','skinXor'][j];return x+' '+r[f]+' → '+s[f]}).join('　｜　')+(k%2?'　｜　顎線 '+b[k-1].doubleCandidates+' → '+b[k].doubleCandidates:'')
}
for(let i of [28,64,66,128,129,131,133,159,164,190]){let n=document.createElement('button');n.textContent=(i/60).toFixed(3)+' 秒';n.onclick=()=>go(i);marks.append(n)}
seek.oninput=()=>go(+seek.value)
document.onkeydown=e=>{if(e.target!==seek&&['ArrowLeft','ArrowRight'].includes(e.key))go(k+(e.key==='ArrowLeft'?-1:1))}
go(+location.hash.slice(1)||129)</script></html>`)
for(const parity of [0,1]){
 for(const rev of [46,47]){
 const d=data.filter(r=>r.rev===rev&&r.half%2===parity)
 console.log(parity,rev,d.length, ...['bangsDiff','leftDiff','rightDiff','skinXor','bangsChange','leftChange','rightChange','skinChange','holes'].map(f=>(d.reduce((n,r)=>n+r[f],0)/d.length).toFixed(1)))
 }}
for(const rev of [46,47]){
const d=jaw.filter(r=>r.rev===rev)
console.log(rev,...['doubleCandidates','oldSitesDouble'].map(f=>d.reduce((n,r)=>n+r[f],0)),d.sort((x,y)=>y.doubleCandidates-x.doubleCandidates).slice(0,4).map(x=>x.from+':'+x.doubleCandidates))}
