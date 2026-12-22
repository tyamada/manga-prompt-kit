<!doctype html><html lang="ja"><meta charset="utf-8"><title>瀬尾凪｜待機骨格 v1</title>
<style>
*{box-sizing:border-box}body{margin:0;font:15px "Yu Gothic UI",sans-serif;color:#162f47;background:#f3f6fa}header{display:flex;justify-content:space-between;align-items:center;padding:16px 2.5%;background:#142e45;color:white}h1{font-size:21px;margin:0}strong{color:#86dfd7}nav,footer{padding:14px 2.5%;display:flex;flex-wrap:wrap;gap:16px;align-items:center}input{accent-color:#007b85;vertical-align:middle}select{padding:6px;border:1px solid #bacad5;border-radius:6px}#sheet{display:flex;gap:3px;margin:0 1.5%;overflow:auto}section{text-align:center;background:white;flex:1;min-width:228px}h2{font-size:16px;margin:10px 0 0}small{color:#526878}svg{display:block;width:100%;margin:auto;max-height:90vh}svg circle{cursor:crosshair}footer{color:#405970}#info{background:#fff;padding:10px 2.5%;min-height:44px;border-top:1px solid #d0dfe8}#rotate{width:220px}.still nav,.still #info,.still #spin{display:none}.still svg{max-height:none}.still footer{font-size:17px}#spin{padding:10px 2.5%}
</style>
<header><h1>瀬尾 凪　｜　待機姿と全身骨格　<strong>169 cm</strong></h1><span>N0278　 /　 REST　01　　 本人基準</span></header>
<nav><select id="view"><option>5方向</option><option>右側</option><option>右前</option><option>正面</option><option>左前</option><option>左側</option><option>骨格を回転（全身）</option></select>
<select id="crop"><option>全身</option><option>顔と首</option><option>上半身</option><option>手と腰</option><option>膝と足</option></select>
<label><input type="checkbox" id="bone" checked>骨格</label><label><input type="checkbox" id="obs">原画の読取点と差</label><label><input type="checkbox" id="detail">顔・指の詳細</label><label><input type="checkbox" id="cloth">髪・衣装の支点</label><label><input type="checkbox" id="far">側面の奥側</label><label>原画 <input id="alpha" type="range" value="72"></label></nav>
<div id="spin" hidden>水平角 <input type="range" id="rotate" min="-180" max="180" value="30">　仰角 <input type="range" id="tilt" min="-90" max="90" value="0"> <span id="degrees"></span></div>
<div id="sheet"></div><footer><b style="color:#0068c3">● 本人右</b><b style="color:#cc431c">● 本人左</b><b style="color:#007f74">● 体幹・頭</b>　破線は補助線　｜　正面・側面から推定、斜めは検証用　｜　靴底から髪の頭頂まで 169 cm</footer>
<div id="info">床から骨盤の基準線は省略。点にカーソルを合わせると親子間の長さと原画との差を表示します。読取点の赤い輪は仮の許容幅を超えた箇所です。</div>
<script>
const {nodes,views}=/*DATA*/, el=id=>document.getElementById(id),on=id=>el(id).checked
if(location.hash==='#still')document.body.className='still'
function draw(){
 const m=el('view').selectedIndex,rot=m===6,order=[1,3,0,4,2],list=m?[rot?0:order[m-1]]:order
 el('spin').hidden=!rot
 el('sheet').innerHTML=list.map(i=>{
 let v=views[i],a=+el('rotate').value*Math.PI/180,b=+el('tilt').value*Math.PI/180
 el('degrees').textContent=el('rotate').value+'° / '+el('tilt').value+'°'
 const pos=k=>{
 if(rot){let [x,y,z]=nodes[k].cm.map(n=>n*930/169),d=x*Math.sin(a)+z*Math.cos(a)
 return [z*Math.sin(a)-x*Math.cos(a),516-(y-465)*Math.cos(b)+d*Math.sin(b),d*Math.cos(b)+(y-465)*Math.sin(b)]}
 let [x,y,d]=v.points[k];return [(x-v.cx)/v.scale,51+(y-v.top)/v.scale,d]}
 let box=['-166 38 332 966','-123 38 246 222','-168 200 336 354','-164 390 328 230','-130 605 260 398'][el('crop').selectedIndex]
 if(rot)box='-191 20 382 1000'
 let svg=rot?'':'<image href="'+v.src+'" opacity="'+el('alpha').value/100+'" x="'+(-v.cx/v.scale)+'" y="'+(51-v.top/v.scale)+'" width="'+v.w/v.scale+'" height="'+v.h/v.scale+'"/>'
 if(!rot)svg+='<path d="M-165 981H165" stroke="#577089" stroke-width="1"/>'
 let dots=''
 for(let k of Object.keys(nodes).sort((u,w)=>pos(u)[2]-pos(w)[2])){
 let n=nodes[k],g=n.group,r=k.endsWith('.R'),l=k.endsWith('.L'),p=n.parent
 if(!p)continue
 let hidden=!rot&&((v.angle===90&&l)||(v.angle===-90&&r))
 if(hidden&&!on('far'))continue
 let [x,y]=pos(k),[u,w]=pos(p),o=rot?null:v.obs[k]
 let color=['hair','cloth'].includes(g)?'#9d3fc6':r?'#0066c4':l?'#d54616':'#007b70'
 let fine=['finger','face','axis'].includes(g),guide=['contact','guide','axis'].includes(g)
 let show=['hair','cloth'].includes(g)?on('cloth'):!fine||on('detail')||/chin|pupil|middle(MCP|PIP|DIP|Tip)/.test(k)
 let jp={pelvis:'骨盤',lumbar:'腰椎',chest:'胸郭',neck:'首',head:'頭',jaw:'下顎',clavicle:'鎖骨',girdle:'肩甲帯',shoulder:'肩',elbow:'肘',wrist:'手首',palm:'掌',hip:'股関節',knee:'膝',ankle:'足首',foot:'足部',toe:'つま先',ballFloor:'母趾球接地',heelFloor:'踵接地',pupil:'瞳',chin:'顎先',middleTip:'中指先'};let msg=(r?'右':l?'左':'')+(jp[k.split('.')[0]]||k)+'　'+p+' → '+k+'　'+n.lengthCm.toFixed(2)+' cm'
 if(o){let ox=(o[0]-v.cx)/v.scale,oy=51+(o[1]-v.top)/v.scale,err=Math.hypot(x-ox,y-oy)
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
</script></html>
