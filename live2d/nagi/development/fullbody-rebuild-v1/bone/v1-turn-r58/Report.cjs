const fs=require('fs'),assert=require('assert/strict')
function csv(name,n){
 const [head,...lines]=fs.readFileSync(name+'.csv','utf8').trim().split(/\r?\n/);
 if(n!==undefined)assert.equal(lines.length,n,name);
 const fields=head.split(',');
 return lines.map(s=>{const values=s.split(',');return Object.fromEntries(fields.map((f,i)=>[f,values[i]]))});
}
const sum=(a,k)=>a.reduce((s,v)=>s+Number(v[k]),0);
let rows=csv('audit/tufts',772),full=csv('audit/visible',193);
const avg=(a,k,w)=>a.reduce((s,v)=>s+Number(v[k])*(w?Number(v[w]):1),0)/(w?sum(a,w):a.length);
for(let strand of ['ear','cheek'])for(let rev of [57,58]){
 let all=rows.filter(v=>v.strand===strand&&+v.rev===rev);
 assert.equal(all.length,193);
 let active=all.filter(v=>+v.rows>0);
 const exact=active.filter(v=>+v.offset===0);
 const next=active.filter(v=>+v.offset!==0);
 console.log(strand,rev,active.length,'width/rough/change',avg(active,'width'),avg(active,'roughness'),sum(all,'change'));
 for(const a of [exact,next])console.log(a.length,sum(a,'matchedRows'),...['edgeMAE','widthMAE','centerMAE'].map(k=>avg(a,k,'matchedRows').toFixed(4)));
}
for(let exact of [true,false]){
 const a=full.filter(x=>(+x.offset===0)===exact);
 console.log(a.length,...['xor57','xor58','earZoneXor57','earZoneXor58','skinCovered57','skinCovered58','hairMiss57','hairMiss58'].map(k=>sum(a,k)))
}
const data=full.map(v=>({...v,parts:rows.filter(r=>r.k===v.k)}))
fs.writeFileSync('strands.html',`<!doctype html><html lang=ja><meta charset=utf-8><title>凪　短い横髪の曲線化</title>
<style>body{background:#142132;color:#f4f7fd;margin:2% auto;padding:0 2%;max-width:1320px;font:16px/1.6 Meiryo,sans-serif}h1{font-size:1.3rem}video,input{width:100%}video{max-height:68vh}button{margin:3px;background:#274766;color:white;border:1px solid #699bc7;border-radius:6px;padding:7px 12px;cursor:pointer}button:hover{background:#3d698a}a{color:#99dcff}table{border-collapse:collapse;width:100%}td,th{text-align:right;padding:5px;border-bottom:1px solid #53657b}th:first-child,td:first-child{text-align:left}p{color:#c5d1de}</style>
<h1>瀬尾凪　画面右の短い横髪　改訂57 → 58</h1>
<video controls muted playsinline src="strands.mp4" id="clip"></video>
<input type="range" min="0" max="192" value="0" id="seek" aria-label="確認時点">
<div id="buttons"></div><p id="time"></p>
<table><thead><tr><th>単独表示</th><th>平均幅</th><th>輪郭の凹凸</th><th>原画との輪郭差</th><th>原画との幅差</th><th>対応する行数</th></tr></thead><tbody id="vals"></tbody></table>
<p>動画は4分の1速。数値は拡大画像上のpx。凹凸は横方向の輪郭の傾きが隣の行で変わる量。原画とは対応候補を取れる行だけを比較し、耳や髪で隠れた部分は推定しない。待機時は専用の絵に切り替わる。</p>
<a href="audit/tufts.csv">毛束別記録</a>　<a href="audit/visible.csv">通常合成の記録</a>　<a href="index.html">耳と肌の比較</a>
<script>const data=${JSON.stringify(data)};
const fmt=x=>Number(x).toFixed(3);
function show(k){
 const r=data[k];seek.value=k;document.getElementById('time').textContent='時刻 '+fmt(k/60)+' 秒　原画 '+r.ref+'　'+(+r.offset===0?'同時刻':'最寄り '+fmt((k+2*r.offset)/60)+' 秒')+'　耳周辺の髪領域の差 '+r.earZoneXor57+' → '+r.earZoneXor58+' px';
 vals.innerHTML=r.parts.map(p=>'<tr><td>'+(p.strand==='ear'?'耳側':'頬側')+' '+p.rev+'</td>'+['width','roughness','edgeMAE','widthMAE','matchedRows'].map((key,i)=>'<td>'+(!+p.rows||(i===2||i===3)&&!+p.matchedRows?'—':i===4?+p[key]:fmt(p[key]))+'</td>').join('')+'</tr>').join('');
}
function go(i){clip.pause();let k=Math.max(0,Math.min(192,i));clip.currentTime=(k+.25)/15;show(k)}
for(let k of [-1,1,25,28,30,46,60,100,112,134,144,156,174,176,188]){let b=document.createElement('button');b.textContent=k===-1?'前へ':k===1?'次へ':fmt(k/60)+'秒';b.onclick=()=>go(k<2?+seek.value+k:k);buttons.append(b)}
seek.oninput=()=>go(+seek.value);clip.ontimeupdate=()=>show(Math.min(192,Math.floor(clip.currentTime*15+.001)));show(0)</script></html>`)
