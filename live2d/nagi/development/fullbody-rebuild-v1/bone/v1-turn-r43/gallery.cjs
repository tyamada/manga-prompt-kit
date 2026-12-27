const fs=require('fs')
const records=fs.readFileSync('audit.csv','utf8').trim().split(/\r?\n/),keys=records.shift().split(',')
const all=records.map(r=>Object.fromEntries(r.split(',').map((v,i)=>[keys[i],i===2||i===5?v:+v])))
if(all.length!==970)throw Error('incomplete')
const out=['group,zone,rev,n,'+keys.slice(6).join(',')]
for(const exact of [true,false])for(const zone of ['all','bangs','short','long','back'])for(const rev of [42,43]){
 const a=all.filter(r=>r.zone===zone&&r.rev===rev&&(!exact||r.offset===0))
 out.push([exact?'exact':'all',zone,rev,a.length,...keys.slice(6).map(k=> (a.reduce((s,r)=>s+r[k],0)/a.length).toFixed(3))].join(','))
}
fs.writeFileSync('summary.csv',out.join('\n')+'\n')
const html=`<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>瀬尾凪｜顔の左右往復　改訂43</title>
<style>body{max-width:1460px;margin:auto;padding:2%;font:16px/1.55 system-ui;background:#eff3fa;color:#192d47}main{background:white;padding:1.4%;border-radius:16px}h1{font-size:1.5em}button,a,select{font:inherit;color:#225478;padding:5px 9px}button,select{border:1px solid #a7bddd;border-radius:8px;background:white}button{cursor:pointer}input{width:100%;accent-color:#137875}img{width:100%;display:block}header{display:grid;grid-template-columns:repeat(4,1fr);text-align:center;font-weight:bold}table{font-variant-numeric:tabular-nums;width:100%;text-align:right;border-collapse:collapse}th,td{padding:.4em;border-bottom:1px solid #cde}section{overflow:auto}small{color:#384d6a}b{margin-left:1em}p{margin:.6em 0}</style>
<h1>瀬尾凪　顔の左右往復 ｜ 改訂43</h1>
<main><button onclick="step(-1)">前</button> <button onclick="step(1)">次</button>
<select id="jump" onchange="go(+this.value)"><option value="14">分け目 0.467秒</option><option value="22">額 0.733秒</option><option value="19">毛束 0.633秒</option><option value="78">耳際 2.600秒</option><option value="18">境界 0.600秒</option><option value="64">後ろ髪 2.133秒</option><option value="17">額 0.567秒</option><option value="35">毛束 1.167秒</option><option value="50">透過 1.667秒</option><option value="63">後ろ髪 2.100秒</option><option value="18">短い横髪 0.600秒</option><option value="66">前髪 2.200秒</option><option value="81">長い横髪 2.700秒</option><option value="54">肩と髪 1.800秒</option><option value="23">左向き 0.767秒</option><option value="72">右向き 2.400秒</option><option value="0">待機</option><option value="48">中間</option></select><b id="time"></b>
<input id="slide" type="range" min="0" max="96" value="23" aria-label="コマ">
<header><span>参照原画</span><span>改訂42</span><span>改訂43</span><span>原画との差</span></header>
<a id="full" style="padding:0"><img id="pic" alt="髪の比較"></a>
<p>桃は原画にだけある髪色、緑は本体だけの髪色。橙は本体で増えた肌色、水色は隠れた肌色。黄は毛束間の候補、赤は周囲に不透明な画素がある透過候補。</p>
<section><table><thead><tr><th>範囲</th><th>髪色の差</th><th>肌色の差</th><th>毛束間の差</th><th>斜めのみ</th><th>細い毛先</th><th>透過候補</th><th>外縁差 px</th></tr></thead><tbody id="rows"></tbody></table></section>
<small>改訂42 → 43。面積は全身高930px換算のpx²。各部位は画像上の区画で、隣接する髪や顔を含みます。矢印キーで移動できます。</small></main>
<p><a href="comparison.mp4">比較動画</a><a href="turn-v3.mp4">全身動画</a><a href="layers.csv">分割原画v61との照合</a><a href="audit.csv">全コマの測定値</a><a href="README.md">判定方法</a></p>
<script>
const data=${JSON.stringify(all)},D=id=>document.getElementById(id)
function step(n){go(Math.max(0,Math.min(96,+D('slide').value+n)))}
function go(i){D('slide').value=i;D('pic').src=D('full').href='cuts/'+i+'.png';let a=data.slice(i*10,i*10+10),r=a[0]
D('time').textContent=i+' / 96　'+r.time.toFixed(3)+' 秒　'+r.art+(r.offset?'　原画は '+(r.offset>0?'+':'')+r.offset+' コマ':'　同時刻')
D('rows').innerHTML=['前髪・頭頂','短い横髪','長い横髪','後ろ髪','全域'].map((label,z)=>'<tr><td>'+label+'</td>'+['hairXor','skinXor','slotsXor','diagLive','tipsLive','clearInside','edge'].map(k=>'<td>'+(k==='edge'&&z!==4?'—':a[z][k].toFixed(2)+' → '+a[z+5][k].toFixed(2))+'</td>').join('')+'</tr>').join('')}
D('slide').oninput=e=>go(+e.target.value);document.onkeydown=e=>{if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();step(e.key==='ArrowLeft'?-1:1)}};go(22)
</script></html>`
new Function(html.split('<script>')[1].split('</script>')[0])
fs.writeFileSync('index.html',html+'\n')
