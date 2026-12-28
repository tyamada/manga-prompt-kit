const fs=require("fs")
const lines=fs.readFileSync("seam.csv","utf8").trim().split(/\r?\n/).slice(1).map(l=>l.split(","))
const rows=lines.map(a=>[+a[3],+a[6],+a[7],+a[8],+a[9],+a[20]])
if(rows.length!==386)throw Error("incomplete")
fs.writeFileSync("index.html",`<!doctype html><html lang="ja"><meta charset="UTF-8"><title>瀬尾凪 ｜ 改訂55　前髪と横髪</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{max-width:1550px;background:#152132;color:#e9eef6;font:16px/1.6 Meiryo,sans-serif;margin:3% auto;padding:0 3%}h1{font-size:1.4em}video,input{width:100%}video{background:#0c1420}button{color:#eaf3ff;border:1px solid #6683a0;background:#223951;padding:.5em .85em;margin:.3em;border-radius:6px;cursor:pointer}button:hover{background:#365878}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}td,th{text-align:right;padding:.5em;border-bottom:1px solid #384b62}th{font-size:.86em}a{color:#91d8ff}#clock{color:#91e6ce}</style>
<h1>瀬尾凪　改訂55　前髪と短い横髪</h1>
<video controls muted playsinline src="compare.mp4"></video>
<input type="range" min="0" max="192" value="0" aria-label="時刻"><div id="clock"></div>
<div id="jump"><button onclick="seek(-1)">前へ</button><button onclick="seek(1)">次へ</button>　</div>
<p>緑は髪色に戻った部分、赤は残った肌色、紫は中間色など、橙は参照原画の肌色に髪が重なった候補。動画は4分の1速。数値は比較用拡大画像の画素数。</p>
<table><thead><tr><th>画面</th><th>肌色の残り 54</th><th>肌色の残り 55</th><th>髪色に復帰</th><th>中間色など</th><th>肌の被覆候補</th></tr></thead><tbody></tbody></table>
<p>肌色の残りは、原画で髪色の部分に限定。肌の被覆候補は接合部周辺で別に測定。原画が同時刻にない場合は最大0.050秒の時刻差を含む。</p>
<a href="turn.mp4">通常速度の全身動画</a>　<a href="detail.png">拡大比較</a>　<a href="seam.csv">測定結果</a>
<script>
const data=${JSON.stringify(rows)},v=document.querySelector('video'),bar=document.querySelector('input')
function show(k){
bar.value=k
const a=data[2*k]
document.querySelector('#clock').textContent=(k/60).toFixed(3)+' 秒　｜　原画 '+((k+2*a[0])/60).toFixed(3)+' 秒　｜　'+(a[0]?'近接時刻':'同時刻')+'　｜　'+k+' / 192'
document.querySelector('tbody').innerHTML=[0,1].map(i=>'<tr><td>'+['左','右'][i]+'</td>'+data[2*k+i].slice(1).map(n=>'<td>'+n+'</td>').join('')+'</tr>').join('')
}
function go(k){v.pause();k=Math.max(0,Math.min(192,k));v.currentTime=(k+.1)/15;show(k)}
function seek(n){go(+bar.value+n)}
bar.oninput=()=>go(+bar.value)
v.ontimeupdate=()=>show(Math.min(192,Math.floor(v.currentTime*15+.001)))
for(const k of [27,34,64,67,100,126,160,176]){let b=document.createElement('button');b.textContent=(k/60).toFixed(3)+'秒';b.onclick=()=>go(k);document.querySelector('#jump').append(b)}
show(0)</script></html>`)
