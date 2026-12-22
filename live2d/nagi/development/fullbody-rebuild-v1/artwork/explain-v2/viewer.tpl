<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>瀬尾凪｜説明　5方向原画 v2</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#edf2f6;color:#183448;font:15px "Yu Gothic UI",sans-serif}header{padding:16px 3%;background:#122b43;color:#fff;display:flex;justify-content:space-between;align-items:center;gap:8px}h1{font-size:20px;margin:0}strong{color:#84e1d5}nav,footer{padding:12px 3%;display:flex;align-items:center;gap:12px;flex-wrap:wrap}button,select{font:inherit;border:1px solid #a3b6c4;background:white;padding:6px 10px;border-radius:5px;color:#15384b;cursor:pointer}input{accent-color:#127e80}#slide{width:94%;margin:0 3% 10px}main{display:grid;grid-template-columns:repeat(5,minmax(165px,1fr));gap:3px;margin:0 1%;overflow:auto}article{background:white;text-align:center;padding:9px 0}a{color:#1a4a71;text-decoration:none}article a{font-weight:bold}svg{display:block;width:100%;max-height:71vh}small{color:#576778}footer{background:#fff;line-height:1.6}#memo{color:#804421}#stat{margin:12px 3%}#front{border-top:3px solid #119395}#more{margin:15px 3%}#more a{text-decoration:underline}
</style>
<header><h1>瀬尾 凪　／　説明　<strong>5方向原画 v2</strong></h1><span id="stamp"></span></header>
<nav><button id="prev">←</button><select id="pick"></select><button id="next">→</button>
<select id="crop"><option>全身</option><option>顔・肩</option><option>腕・手</option><option>膝・足元</option></select>
<label><input id="arm" type="checkbox">右腕の推定投影</label><label><input id="rule" type="checkbox">高さの目安</label></nav>
<input id="slide" type="range" min="0" step="1"><main id="sheet"></main>
<div id="stat"></div><footer><span id="memo"></span><span>本人基準。上の方向名から原寸を開けます。右腕の点線は奥側も透過表示。観測できない奥行きと指のひねりは推定です。</span></footer>
<div id="more"><a href="README.md">確認記録</a>　<a href="audit.csv">各時刻の検査表</a>　<a href="views.csv">全方向の参照元と判定</a></div>
<script>
const seq=/*DATA*/,el=k=>document.getElementById(k),sec=f=>(f/30).toFixed(3)
let cur=0
el('pick').innerHTML=seq.map((r,i)=>'<option>'+sec(r.f)+' 秒　F'+r.f+'　'+r.id+'</option>').join('')
el('slide').max=seq.length-1
function show(i){
 cur=Math.max(0,Math.min(i,seq.length-1));let r=seq[cur]
 el('slide').value=cur;el('pick').selectedIndex=cur
 el('stamp').textContent='動作内 '+sec(r.f)+' 秒　｜　通し '+sec(105+r.f)+' 秒　｜　旧動画 '+sec(6+r.f)+' 秒'
 el('sheet').innerHTML=r.art.map((v,j)=>{
 let text=['右側 90°','右前 45°','正面原画','左前 45°','左側 90°'][j]
 let box=['-252 -26 504 985','-154 -5 308 264','-252 170 477 403','-165 575 330 380'][el('crop').selectedIndex]
 let svg='<image href="'+v.path+'" x="'+(-v.cx/v.s)+'" y="'+(-v.t/v.s)+'" width="'+v.w/v.s+'" height="'+v.h/v.s+'"/>'
 if(el('rule').checked)for(let y of [0,98,152,204,339,628,930])svg+='<path d="M-250 '+y+'h500" stroke="#0a8795" opacity=".6" stroke-dasharray="6 4" stroke-width="1.3"/>'
 if(el('arm').checked){
 let parent='shoulder'
 for(let key of Object.keys(v.p)){
 if(key==='shoulder')continue
 if(/MCP|CMC/.test(key)&&key!=='thumbMCP')parent='palm'
 let [x,y]=v.p[key],[u,w]=v.p[parent],big=['elbow','wrist','palm'].includes(key)
 svg+='<path d="M'+u+' '+w+'L'+x+' '+y+'" stroke="#0073b7" stroke-width="'+(big?3:1.45)+'" '+(v.a<0?'stroke-dasharray="5 3"':'')+'/><circle cx="'+x+'" cy="'+y+'" r="'+(big?5:2.1)+'" fill="#005491" stroke="white"/>'
 parent=key
 }}
 return '<article '+(j===2?'id="front"':'')+'><a href="'+v.path+'">'+text+'</a><svg viewBox="'+box+'">'+svg+'</svg><small>'+(j===2?r.id:r.f===25||r.id==='N0278'?'v6 基準':v.status.filter(s=>s==='遮蔽候補').length+' / 3 点が遮蔽候補')+'</small></article>'
 }).join('')
 el('stat').textContent='正面との距離（身長930 px換算）　右肘 '+r.fit[0]+' px　／　手首中心と旧読取点 '+r.fit[1]+' px　／　右中指先 '+r.fit[2]+' px'
 el('memo').textContent=r.note+(r.f===25||r.id==='N0278'?'':'　袖口と旧読取点 '+r.cuff+' px')
}
el('prev').onclick=()=>show(cur-1);el('next').onclick=()=>show(cur+1);el('slide').oninput=e=>show(+e.target.value);el('pick').onchange=e=>show(e.target.selectedIndex)
for(let k of ['crop','arm','rule'])el(k).onchange=()=>show(cur)
document.onkeydown=e=>{if(e.target.tagName==='SELECT'||e.target.tagName==='INPUT')return;if(e.key==='ArrowLeft')show(cur-1);if(e.key==='ArrowRight')show(cur+1)}
show(Math.max(0,seq.findIndex(x=>x.id===location.hash.slice(1))))
</script></html>
