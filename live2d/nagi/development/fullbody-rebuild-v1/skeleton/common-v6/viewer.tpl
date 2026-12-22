<!doctype html><html lang="ja"><meta charset="utf-8"><title>瀬尾凪｜共通骨格 v6</title>
<style>
*{box-sizing:border-box}body{margin:0;font:15px "Yu Gothic UI",sans-serif;color:#162f47;background:#f3f6fa}header{display:flex;justify-content:space-between;align-items:center;padding:16px 2.5%;background:#142e45;color:white}h1{font-size:21px;margin:0}strong{color:#86dfd7}nav,footer{padding:14px 2.5%;display:flex;flex-wrap:wrap;gap:16px;align-items:center}input{accent-color:#007b85;vertical-align:middle}select{padding:6px;border:1px solid #bacad5;border-radius:6px}#sheet{display:flex;gap:3px;margin:0 1.5%;overflow:auto}section{text-align:center;background:white;flex:1;min-width:228px}h2{font-size:16px;margin:10px 0 0}small{color:#526878}svg{display:block;width:100%;margin:auto;max-height:90vh}svg circle{cursor:crosshair}footer{color:#405970}#info{background:#fff;padding:10px 2.5%;min-height:44px;border-top:1px solid #d0dfe8}#rotate{width:220px}.still nav,.still #info,.still #spin{display:none}.still svg{max-height:none}.still footer{font-size:17px}#spin{padding:10px 2.5%}
</style>
<header><h1>瀬尾 凪　｜　<span id="title"></span>　全身骨格　<strong>169 cm</strong></h1><span>COMMON　06　　 本人基準</span></header>
<nav><select id="pose"><option>待機 N0278</option><option>説明 0.833秒 N0275</option></select><select id="view"><option>5方向</option><option>右側</option><option>右前</option><option>正面</option><option>左前</option><option>左側</option><option>骨格を回転（全身）</option></select>
<select id="crop"><option>全身</option><option>顔と首</option><option>上半身</option><option>手と肘</option><option>膝と足</option></select>
<label><input type="checkbox" id="before">補正前の骨格</label><label><input type="checkbox" id="bone" checked>骨格</label><label><input type="checkbox" id="obs">原画の読取点と差</label><label><input type="checkbox" id="detail">顔・指の詳細</label><label><input type="checkbox" id="cloth">髪・衣装の支点</label><label><input type="checkbox" id="far">側面の奥側</label><label>原画 <input id="alpha" type="range" value="72"></label></nav>
<div id="spin" hidden>水平角 <input type="range" id="rotate" min="-180" max="180" value="30">　仰角 <input type="range" id="tilt" min="-90" max="90" value="0"> <span id="degrees"></span></div>
<div id="sheet"></div><footer><b style="color:#0068c3">● 本人右</b><b style="color:#cc431c">● 本人左</b><b style="color:#007f74">● 体幹・頭</b><b style="color:#8e3ca3">● 正面の補正後</b>　破線は補助線　｜　回転表示は元の骨格　｜　赤い輪は読取幅の外　｜　靴底から髪の頭頂まで 169 cm</footer>
<div id="info">床から骨盤の基準線は省略。点にカーソルを合わせると親子間の長さと原画との差を表示します。読取点の赤い輪は仮の許容幅を超えた箇所です。</div>
<script>
const {poses,previous,delta}=/*DATA*/, el=id=>document.getElementById(id),on=id=>el(id).checked
if(location.hash){el('before').checked=location.hash.includes('raw');if(location.hash.includes('face')){el('crop').selectedIndex=1;el('detail').checked=true;el('alpha').value=96}document.body.className='still';el('pose').selectedIndex=location.hash.includes('explain')?1:0;el('obs').checked=location.hash.includes('err');if(location.hash.includes('arm'))el('crop').selectedIndex=3}
function draw(){
 const f=el("pose").selectedIndex,{name,nodes,views}=(on("before")?previous:poses)[f];el("title").textContent=f?"説明 0.833秒"+(on("before")||el("view").selectedIndex===6?"　骨格":"　正面補正"):"待機";const m=el('view').selectedIndex,rot=m===6,order=[1,3,0,4,2],list=m?[rot?0:order[m-1]]:order
 el('spin').hidden=!rot
 el('sheet').innerHTML=list.map(i=>{
 let v=views[i],a=+el('rotate').value*Math.PI/180,b=+el('tilt').value*Math.PI/180
 el('degrees').textContent=el('rotate').value+'° / '+el('tilt').value+'°'
 const pos=k=>{
 if(rot){let [x,y,z]=nodes[k].cm.map(n=>n*930/169),d=x*Math.sin(a)+z*Math.cos(a)
 return [z*Math.sin(a)-x*Math.cos(a),516-(y-465)*Math.cos(b)+d*Math.sin(b),d*Math.cos(b)+(y-465)*Math.sin(b)]}
 let [x,y,d]=(v.display||v.points)[k];return [(x-v.cx)/v.scale,51+(y-v.top)/v.scale,d]}
 let box=[(i===4&&f?'-244 38 414 966':'-207 38 414 966'),'-123 38 246 222','-250 184 465 454',(i===4&&f?'-249 227 428 399':'-207 227 414 399'),'-130 605 260 398'][el('crop').selectedIndex]
 if(rot)box='-272 15 544 1002'
 let svg=rot?'':'<image href="'+v.src+'" opacity="'+el('alpha').value/100+'" x="'+(-v.cx/v.scale)+'" y="'+(51-v.top/v.scale)+'" width="'+v.w/v.scale+'" height="'+v.h/v.scale+'"/>'
 if(!rot)svg+='<path d="M-165 981H165" stroke="#577089" stroke-width="1"/>'
 let dots=''
 for(let k of Object.keys(nodes).sort((u,w)=>pos(u)[2]-pos(w)[2])){
 let n=nodes[k],g=n.group,r=k.endsWith('.R'),l=k.endsWith('.L'),p=n.parent
 if(!p)continue
 let hidden=!rot&&((v.angle===90&&l)||(v.angle===-90&&r))
 const visibleHand=f&&v.angle===-90&&r&&(/^(palm|wrist)/.test(k)||g==='finger')
 if(visibleHand)hidden=false
 if(hidden&&!on('far'))continue
 let [x,y]=pos(k),[u,w]=pos(p),o=rot?null:v.obs[k]
 if(visibleHand&&k==='wrist.R'&&!on('far')){u=x+(u-x)*.45;w=y+(w-y)*.45}
 let corrected=f&&!rot&&v.angle===0&&!on('before')&&delta[k]&&k!=='chest';let color=corrected?'#8e3ca3':['hair','cloth'].includes(g)?'#9d3fc6':r?'#0066c4':l?'#d54616':'#007b70'
 let fine=['finger','face','axis'].includes(g),guide=['contact','guide','axis'].includes(g)
 let show=['hair','cloth'].includes(g)?on('cloth'):!fine||on('detail')||/chin|pupil|thumb|middle(MCP|PIP|DIP|Tip)/.test(k)
 let jp={pelvis:'骨盤',lumbar:'腰椎',chest:'胸郭',neck:'首',head:'頭',jaw:'下顎',clavicle:'鎖骨',girdle:'肩甲帯',shoulder:'肩',elbow:'肘',wrist:'手首',palm:'掌',hip:'股関節',knee:'膝',ankle:'足首',foot:'足部',toe:'つま先',ballFloor:'母趾球接地',heelFloor:'踵接地',pupil:'瞳',chin:'顎先',middleTip:'中指先'};let msg=(r?'右':l?'左':'')+(jp[k.split('.')[0]]||k)+'　'+p+' → '+k+'　'+n.lengthCm.toFixed(2)+' cm'
 if(corrected)msg+='（補正表示・長さは元の骨）';if(o){let ox=(o[0]-v.cx)/v.scale,oy=51+(o[1]-v.top)/v.scale,err=Math.hypot(x-ox,y-oy)
 msg+='　'+o[2]+'との差 '+err.toFixed(1)+' px（目安 ±'+o[3]+'）'
 if(on('obs'))dots+='<path stroke="#ad1741" stroke-width="1.5" d="M'+x+' '+y+'L'+ox+' '+oy+'"/><circle fill="none" cx="'+ox+'" cy="'+oy+'" r="5" stroke="'+(err>o[3]?'#e21149':'#394961')+'" stroke-width="1.8"/>'
 }else msg+=hidden?'　遮蔽':'　個別の読取なし'
 if(!show||!on('bone'))continue
 if(p!=='floor')for(let border of [true,false])svg+='<path d="M'+u+' '+w+'L'+x+' '+y+'" opacity="'+(hidden?.32:.95)+'" stroke="'+(border?'white':color)+'" stroke-width="'+((fine?1.55:3.4)+(border?1.8:0))+'" '+(guide||hidden?'stroke-dasharray="5 4"':'')+'/>'
 dots+='<circle data-info="'+msg+'" cx="'+x+'" cy="'+y+'" r="'+(fine?2.3:4.6)+'" stroke="white" stroke-width="1.3" fill="'+color+'"><title>'+msg+'</title></circle>'
 }
 return '<section><h2>'+(rot?'3D 骨格':v.name+'　'+Math.abs(v.angle)+'°')+'</h2><small>'+(rot?'推定図':Math.abs(v.angle)==45?'検証用':'採寸用')+'</small><svg viewBox="'+box+'">'+svg+dots+'</svg></section>'
 }).join('')
}
document.oninput=draw;document.onmouseover=e=>{if(e.target.dataset.info)el('info').textContent=e.target.dataset.info};draw()
if(location.hash==='#audit'){
 const cols=[[1,3,'正面　両目・鼻・顎','-78 85 156 146'],[1,3,'正面　首と肩','-92 144 184 172'],[1,2,'右前45°','-80 85 176 165'],[1,5,'左側90°','-106 85 176 165']]
 let html=''
 for(const before of [true,false])for(const [f,v,title,box] of cols){
  el('before').checked=before;el('pose').selectedIndex=f;el('view').selectedIndex=v
  el('alpha').value=92;el('obs').checked=true;el('detail').checked=true
  draw()
  const svg=el('sheet').querySelector('svg');svg.setAttribute('viewBox',box)
  html+='<section><h2>'+(before?'骨格　':'補正後　')+title+'</h2>'+svg.outerHTML+'</section>'
 }
 el('sheet').style.cssText='display:grid;grid-template-columns:repeat(4,1fr);gap:6px'
 el('sheet').innerHTML=html;el('title').textContent='説明　顔と首の比較'
}
</script></html>
