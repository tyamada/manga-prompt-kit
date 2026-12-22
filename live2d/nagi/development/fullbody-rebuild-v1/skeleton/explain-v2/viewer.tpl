<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>瀬尾凪｜説明・全身3D骨格 v2</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#142b42;background:#f2f6f9;font:15px "Yu Gothic UI",sans-serif}header,nav,footer{display:flex;align-items:center;flex-wrap:wrap;gap:14px;padding:13px 2vw}header{background:#122b45;color:white}h1{font-size:21px;margin:0}strong{color:#8ae5db}button,select{font:inherit;padding:5px 10px;border-radius:6px;border:1px solid #adc3cf;background:white;color:inherit}button:hover{background:#d0f3ed}input{accent-color:#007d79}main{display:flex;gap:3px;overflow:auto;margin:0 1vw}section{text-align:center;background:white;flex:1;min-width:210px;padding-top:9px}svg{width:100%;display:block;max-height:69vh}a{color:#23608b}#time{width:96%;margin:2px 2% 12px}#detail{padding:12px 2vw;background:white}footer{font-size:14px}#play{color:white;background:#006e6b}circle{cursor:crosshair}
</style>
<header><h1>瀬尾 凪　／　説明　<strong>全身3D骨格 v2</strong></h1><span id="stamp"></span></header>
<nav><button id="play">▶ 再生</button><button id="back">−1 F</button><button id="next">+1 F</button><select id="pick"></select>
<select id="crop"><option>全身</option><option>上半身</option><option>右腕・手</option><option>顔</option><option>脚・接地</option></select>
<label><input type="checkbox" id="art" checked>原画</label><label><input type="checkbox" id="bone" checked>骨格 v2</label><label><input type="checkbox" id="old">v1も重ねる</label><label><input type="checkbox" id="marks">読取点と差</label><label><input type="checkbox" id="raw">顔の表示補正前</label></nav>
<input type="range" id="time" min="0" max="84" value="25"><main id="stage"></main>
<div id="detail">関節にカーソルを合わせると、3D座標と投影差を表示します。</div>
<footer>青は身体、緑は指と接地、紫は補助点、朱は読取幅外。橙の破線はv1。隠れた骨も透視表示します。再生中と原画のないフレームは骨格のみです。左右は本人基準です。<a href="frames.csv">時刻別の記録</a></footer>
<script>
const d=/*DATA*/,el=id=>document.getElementById(id),s=d.sheets
let f=25,slot=10,timer
el('pick').innerHTML='<option>補間フレーム</option>'+s.map(o=>'<option>'+ (o.f/30).toFixed(3)+' 秒　'+o.id+'</option>').join('')
function show(t,n){
 f=Math.max(0,Math.min(84,t));slot=n??s.findIndex(o=>o.f===f)
 const entry=s[slot],xyz=d.frames[f],crop=el('crop').selectedIndex
 el('pick').selectedIndex=slot+1;el('time').value=f
 el('stamp').textContent='F'+f+' ／ '+(f/30).toFixed(3)+' 秒　通し '+((f+105)/30).toFixed(3)+' 秒　'+(entry?entry.id:'補間')
 el('stage').innerHTML=[90,45,0,-45,-90].map((a,j)=>{
 const v=entry?.views[j],rad=a*Math.PI/180,title=['右側 90°','右前 45°','正面','左前 45°','左側 90°'][j]
 const pt=xyz.map(([x,y,z],i)=>{let q=v?.points[i];return (!q||el('raw').checked)?[-Math.cos(rad)*x+Math.sin(rad)*z,930-y,q?q[2]:-1,...(q?q.slice(3):[])]:q})
 let x=pt[d.names.indexOf('wrist.R')][0],box=['-252 -24 504 980','-255 -12 510 590',(x-165)+' 152 330 428','-145 -10 290 240','-175 500 350 453'][crop]
 let svg='<svg viewBox="'+box+'">'
 if(!timer&&v&&el('art').checked)svg+='<image href="'+v.path+'" x="'+(-v.cx/v.s)+'" y="'+(-v.top/v.s)+'" width="'+(v.w/v.s)+'" height="'+(v.h/v.s)+'" opacity="'+(el('bone').checked?.78:1)+'"/>'
 svg+='<path d="M-250 930H250" stroke="#97b1b6"/>'
 if(el('old').checked){
  const prior=d.old[f].map(([x,y,z],i)=>{let ox=-Math.cos(rad)*x+Math.sin(rad)*z,oy=930-y
   if(v&&!el('raw').checked){ox+=pt[i][0]+Math.cos(rad)*xyz[i][0]-Math.sin(rad)*xyz[i][2];oy+=pt[i][1]-930+xyz[i][1]}
   return [ox,oy]})
  prior.forEach(([x,y],i)=>{if(d.parent[i]<=0)return
   const [u,w]=prior[d.parent[i]]
   svg+='<path d="M'+u+' '+w+'L'+x+' '+y+'" stroke="#e47605" stroke-dasharray="4 3" stroke-width="2.4"/>'
  })
 }
 let dots=''
 pt.forEach(([u,w,flag,ox,oy],i)=>{
 let parent=d.parent[i];if(parent<=0)return
 let [b,c]=pt[parent],g=d.groups[i],col=g==='body'?'#005498':g==='finger'||g==='contact'?'#007961':'#89478d',big=g==='body'
 let dif=ox===undefined?null:Math.hypot(u-ox,w-oy)
 if(el('bone').checked){
 svg+='<path d="M'+b+' '+c+'L'+u+' '+w+'" stroke="'+col+'" stroke-width="'+(big?2.8:1.35)+'"/>'
 dots+='<circle data-i="'+i+'" data-d="'+(dif===null?'未採点':dif.toFixed(2)+' px')+'" cx="'+u+'" cy="'+w+'" r="'+(big?4.1:2.05)+'" stroke="white" stroke-width=".7" fill="'+(!timer&&flag===1&&!el('raw').checked?'#ef4920':col)+'"/>'
 }
 if(!timer&&dif!==null&&el('marks').checked)dots+='<path d="M'+u+' '+w+'L'+ox+' '+oy+'" stroke="#cf4120" stroke-width="1.4"/><circle cx="'+ox+'" cy="'+oy+'" r="3" stroke="#bb3319" fill="white" pointer-events="none"/>'
 })
 return '<section>'+(v?'<a href="'+v.path+'">'+title+'</a>':title)+svg+dots+'</svg></section>'
 }).join('')
}
el('stage').onmouseover=e=>{let i=e.target.dataset.i;if(i)el('detail').textContent=d.names[i]+'　本人右・上・前（cm）　'+d.frames[f][i].map(x=>(x*169/930).toFixed(2)).join(' ／ ')+'　投影差 '+e.target.dataset.d}
function stop(){clearInterval(timer);timer=null;el('play').textContent='▶ 再生'}
el('play').onclick=()=>{if(timer){stop();show(f,slot);return}if(f===84)show(0);el('play').textContent='Ⅱ 停止';let start=performance.now(),first=f;timer=setInterval(()=>{show(first+Math.floor((performance.now()-start)*.03));if(f===84){stop();show(84)}},33)}
el('back').onclick=()=>{stop();show(f-1)};el('next').onclick=()=>{stop();show(f+1)}
el('time').oninput=e=>{stop();show(+e.target.value)}
el('pick').onchange=e=>{stop();let i=e.target.selectedIndex-1;if(i>=0)show(s[i].f,i);else show(f)}
for(let k of ['crop','art','bone','marks','raw','old'])el(k).onchange=()=>show(f,slot)
show(25)
</script></html>
