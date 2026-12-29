<!doctype html><html lang="ja"><meta charset="utf-8"><title>瀬尾凪　横髪の根元案</title>
<style>body{background:#0c192a;color:#e4edf6;font:16px/1.6 system-ui;max-width:1380px;margin:2em auto;padding:0 2vw}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:10px}article{background:#18293f;text-align:center;padding:.5em;border-radius:9px}svg{width:100%;display:block}button,select{padding:.5em;background:#263e59;border:1px solid #567086;color:white;border-radius:6px;font:inherit}h1{font-size:24px}label{margin-left:1em}b{color:#49ffe2}strong{color:#ffb13c}a{color:#86d6ff}</style>
<h1>横髪の根元　／　待機姿の8方向</h1>
<p>○ は根元候補、破線は頭の裏側も透かした推定経路。正面の白い横線は改訂61の動作用メッシュ上端。原画の線と比べるときは表示を切り替えてください。</p>
<select id="variant"><option value="middle">推奨候補　上部の地色</option><option value="high">頭頂に近い案</option><option value="low">低めの案</option></select>
<select id="layer"><option value="stack">原画の再合成</option><option value="layers/bangs">前髪</option><option value="layers/side">横髪</option><option value="layers/back">後ろ髪</option></select>
<label><input id="s" type="checkbox" checked><b>短い横髪</b></label><label><input id="l" type="checkbox" checked><strong>長い横髪</strong></label>
<label><input id="line" type="checkbox" checked>現在の上端</label>
<p>根元の位置だけを比較するため、3案で途中から先の経路は共通です。左右は画面基準。奥側の線は実際の露出を示しません。</p>
<section></section>
<p><a href="../v1-turn-r61-view-audit/index.html">改訂61の比較結果</a>　<a href="README.md">測定方法と実装案</a></p>
<script>
const {views,tracks,variants}=TRACKS
const names="正面 右前45° 右側面 右後45° 背面 左後45° 左側面 左前45°".split(" ")
const el=id=>document.getElementById(id)
function draw(){document.querySelector('section').innerHTML=views.map((v,i)=>{
 let p='<article>'+names[i]+'<svg viewBox="230 40 180 152"><image href="../../artwork/N0278/hair-8views-v14/'+el('layer').value+'/'+v+'.png" width="640" height="1024"/>'
 for(let g of [0,1])if(el(g?'l':'s').checked)for(let sign of [-1,1]){
 let a=Math.PI*i/4,c=g?'#ffb13c':'#49ffe2'
 let pts=[variants[el('variant').value][g],...(g?tracks.long:tracks.short).slice(1)].map(([u,y,z])=>[320+sign*u*Math.cos(a)+z*Math.sin(a),y])
 p+='<polyline fill="none" stroke="'+c+'" stroke-width="1.2" stroke-dasharray="3 1.6" points="'+pts.join(' ')+'"/><circle cx="'+pts[0][0]+'" cy="'+pts[0][1]+'" r="2.4" stroke="'+c+'" stroke-width="1.2" fill="#112034"/>'
 }
 if(i===0&&el('line').checked)p+='<path stroke="white" stroke-width="1" d="M267 84.47h17 M360.6 84.47h7.4 M272 159.43h18 M355 149.43h15"/>'
 return p+'</svg></article>'}).join('')}
document.querySelectorAll('select,input').forEach(a=>a.onchange=draw);draw()
</script></html>
