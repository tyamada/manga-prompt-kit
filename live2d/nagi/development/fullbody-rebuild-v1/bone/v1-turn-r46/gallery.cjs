const fs=require('fs')
const read=file=>{
 const lines=fs.readFileSync(file,'utf8').trim().split(/\r?\n/),keys=lines.shift().split(',')
 return lines.map(l=>Object.fromEntries(l.split(',').map((v,i)=>[keys[i],v])))
}
const rows=read('face.csv')
if(rows.length!==291)throw Error('Incomplete')
const keys=Object.keys(rows[0]).slice(5),summary=['reference,revision,count,'+keys.join(',')]
for(const exact of [false,true])for(const rev of ['art','45','46']){
 const sub=rows.filter(r=>r.rev===rev&&(!exact||+r.offset===0))
 summary.push([exact?'exact':'all',rev,sub.length,...keys.map(k=>{
 const a=sub.filter(r=>r[k]!=='')
 return (a.reduce((s,r)=>s+(+r[k]),0)/a.length).toFixed(4)
 })].join(','))}
fs.writeFileSync('summary.csv',summary.join('\n')+'\n')
const html=`<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>瀬尾凪 ｜ 改訂46　顔の左右往復</title>
<style>
body{background:#edf2f6;color:#132c44;font:16px/1.55 system-ui;margin:auto;max-width:1280px;padding:1.5%}h1{font-size:1.35em}h1 small{font-weight:400}main{background:white;padding:1.4%;border-radius:12px}button,select,a{color:#10576a;font:inherit;margin:.25em;border-radius:5px}button,select{padding:.35em .75em;background:#f6fafa;border:1px solid #91b5b9;cursor:pointer}button[aria-pressed=true]{background:#11565f;color:white}input,img{width:100%;accent-color:#146378}table{border-collapse:collapse;width:100%;text-align:right;font-variant-numeric:tabular-nums}td,th{padding:5px 10px;border-bottom:1px solid #ddd;white-space:nowrap}td:last-child{background:#e6f5ef}section{overflow:auto}td:first-child,th:first-child{text-align:left}#status{padding:.3em}p{margin:.45em 0}header{display:grid;grid-template-columns:repeat(4,1fr);text-align:center;font-weight:bold}small{color:#385574}
</style>
<h1>瀬尾凪　顔の左右往復　<small>改訂45・46 ／ 30 fps</small></h1>
<main><button onclick="step(-1)">前</button><button onclick="step(1)">次</button>
<select id="jump" onchange="go(+this.value)"><option value="0">待機</option><option value="1">開始</option><option value="23">0.767秒</option><option value="48">1.600秒</option><option value="72">2.400秒</option><option value="95">3.167秒</option></select>
<button id="mode" onclick="diff=!diff;go(n)">差分も見る</button><b id="status"></b>
<input aria-label="コマ" type="range" id="slider" min="0" max="96" oninput="go(+this.value)">
<div id="legend"><header><span>正面原画</span><span>改訂45</span><span>改訂46</span><span>原画との差</span></header></div>
<a id="link"><img id="frame" alt="正面原画とモデルの拡大比較"></a>
<small id="note">橙は肌色の増加、水色は減少。桃は原画だけの髪、緑はモデルだけの髪。黄は毛束間の候補。</small>
<details open><summary id="midTitle"></summary>
<div style="display:flex;gap:8px;background:#e3eaf2;padding:6px;text-align:center">
<div style="width:49%">改訂45　中間<img id="before" alt="改訂45の半コマ位置"></div>
<div style="width:49%">改訂46　中間<img id="after" alt="改訂46の半コマ位置"></div></div>
<p id="ink"></p></details>
<section><table><thead><tr><th>測定項目</th><th>正面原画</th><th>改訂45</th><th>改訂46</th></tr></thead><tbody id="result"></tbody></table></section>
<small>左右キーで移動。単位は拡大画面の画素。位置と面積は原画との差、段差と細部は各画像の測定値です。顎下端は明るい肌の推定位置です。</small>
<p><a href="face.mp4">顔の動画</a><a href="comparison.mp4">差分動画</a><a href="turn-v3.mp4">全身動画</a><a href="face.csv">全測定値</a><a href="README.md">検査方法</a></p></main>
<script>
const data=${JSON.stringify(rows)},el=id=>document.getElementById(id)
const ink=${JSON.stringify(read("ink.csv"))},details=${JSON.stringify(read("detail.csv"))}
let n=23,diff=false
function step(i){go(Math.max(0,Math.min(96,n+i)))}
function go(i){
 n=i;el('slider').value=i;el('jump').value=i
 const j=Math.min(i,95),m=ink[j]
 el("midTitle").textContent="顎線の比較　"+j+" → "+(j+1)+"コマの中間　"+((j+.5)/30).toFixed(3)+"秒"
 el("before").src="middle/45-"+j+".png";el("after").src="middle/46-"+j+".png"
 el("ink").textContent=+m.samples?"両端の濃さからの平均のずれ　"+m.absDeviation45+" → "+m.absDeviation46+"　（測定 "+m.samples+" 列）":"両端で追跡条件を満たす列がないため画像のみ比較"
 const a=data.slice(i*3,i*3+3),r=a[0]
 el('link').href=el('frame').src=(diff?'cuts/':'face/')+i+'.png'
 el('status').textContent=i+' / 96　'+r.time+'秒　'+r.ref+(+r.offset?'　原画 '+r.offset+'コマ':'　同時刻')
 el('note').hidden=el('legend').hidden=!diff;el('mode').textContent=diff?'顔を拡大':'差分も見る'
 el('result').innerHTML=Object.entries({jawError:'顎の位置差',cheekError:'頬の位置差',hairEdge20:'肌と髪の境界位置差',skinXor:'肌色の面積差',jawRough:'顎の段差',forePixels:'額の細部候補',changeMismatch:'前コマからの変化位置の差',oneFrame:'直前の1コマだけ変化した候補',edgeMovement:'顎の前コマからの移動量'}).map(([k,s])=>'<tr><td>'+s+'</td>'+a.map(b=>'<td>'+(b[k]===''?'—':(+b[k]).toLocaleString('ja-JP',{maximumFractionDigits:3}))+'</td>').join('')+'</tr>').join('')
 const r2=details[i]
 for(const [key,label] of [["browEdge","眉際の濃淡の段差"],["neckStep","耳下と首の濃淡の段差"]])el("result").innerHTML+="<tr><td>"+label+"</td><td>—</td><td>"+r2[key+45]+"</td><td>"+r2[key+46]+"</td></tr>"
}
document.onkeydown=e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();step(e.key==='ArrowLeft'?-1:1)}}
go(23)
</script></html>`
const ctx={document:{getElementById(id){return this[id]??={}}}}
require('vm').runInNewContext(html.split('<script>')[1].split('</script>')[0],ctx)
for(let i=0;i<97;i++)for(let m=0;m<2;m++){
 require('vm').runInNewContext('diff='+!!m+';go('+i+')',ctx)
 if(!fs.existsSync(ctx.document.before.src)||!fs.existsSync(ctx.document.after.src)||!fs.existsSync(ctx.document.frame.src)||/NaN|undefined/.test(ctx.document.result.innerHTML))throw Error(i)}
fs.writeFileSync('index.html',html+'\n')
