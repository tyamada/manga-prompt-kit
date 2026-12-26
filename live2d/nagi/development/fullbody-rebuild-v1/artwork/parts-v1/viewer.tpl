<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>瀬尾 凪　原画分割 v1</title>
<style>
*{box-sizing:border-box}body{background:#eff3f8;color:#1a314b;font:14px system-ui,sans-serif;margin:0}main{max-width:1140px;margin:auto;padding:22px}header,nav,.row{display:flex;align-items:center;justify-content:space-between;gap:9px;flex-wrap:wrap}h1{font-size:21px;margin:0}small,footer{color:#4d6580}article{display:grid;grid-template-columns:1fr 272px;gap:14px;margin:17px 0}aside,section{background:white;border-radius:14px;padding:17px}nav{margin:15px 0;justify-content:flex-start}button,select{font:inherit;border:1px solid #cbd5e1;color:inherit;background:white;border-radius:7px;padding:7px;cursor:pointer}button.active,button:hover{background:#203e6b;color:white}input{accent-color:#166f76}aside label{display:block;margin:10px 0}aside select{width:100%}p{line-height:1.75}h3{font-size:14px;margin:14px 0 6px}#panels{display:grid;grid-template-columns:1fr 1fr;gap:6px}figure{margin:0}figcaption{text-align:center;font-weight:bold;margin:0 0 9px}canvas{width:100%;height:min(66vh,680px);background:#f3f5fa;border-radius:8px}#note{color:#137169;font-weight:bold}hr{border:none;border-top:1px solid #dae1ec;margin:16px 0}@media(max-width:740px){article{grid-template-columns:1fr}main{padding:10px}section{padding:8px}canvas{height:44vh}}
</style>
<main><header><h1>瀬尾 凪　全身原画 v3　／　パーツ分割 v1</h1><small>原寸 640 × 1024 px　　左右は本人基準</small></header>
<article><section><div id="panels"><figure><figcaption>正面原画</figcaption><canvas id="ref"></canvas></figure><figure><figcaption id="viewname">再合成</figcaption><canvas id="mix"></canvas></figure></div>
<nav id="zooms"></nav><div class="row"><span id="note">読み込み中</span><select id="bg"><option value="#f2f5fb">明るい背景</option><option value="#384665">暗い背景</option><option value="#fff">白</option></select></div></section>
<aside><div class="row"><b>表示するパーツ</b><button id="reset">待機に戻す</button></div><div id="groups"></div>
<hr><label><input type="checkbox" id="under" checked> 隠れた面の補完</label><label><input type="checkbox" id="map"> 分割境界の色分け</label>
<h3>差し替えの試着</h3><select id="alt"><option>待機</option><option>閉眼</option><option>開口</option><option>左右の手のひら</option><option>左右の手の甲</option></select>
<h3>1枚ずつ確認</h3><select id="solo"><option>全体</option></select><p id="target"></p></aside></article>
<footer>待機時の一致はPSDのレイヤーを再読込して測定。非表示にした箇所の補完は確認用に下層を表示します。動作時のマスク・変形は未設定です。</footer></main>
<script>
const data=/*DATA*/, $=x=>document.getElementById(x)
const groups=['後ろ髪','頭頂・前髪','短い横髪・こめかみ','長い横髪','顔・耳','眉・目','鼻・口','首・シャツ・襟','リボン','袖・カフス','両手・指','腰帯・スカート','脚・靴下・靴']
const tests=[/^Hair_(Back|SideBack)/,/^Hair_(Crown|Bang)/,/^Hair_(Short|Temple)/,/^Hair_Long/,/^(Face|Chin$|JawLine|Ear)/,/^(Brow|Iris|Glint|Lash|Lid|Sclera)/,/^(Nose|Lip)/,/^(Neck|ChinShadow|Shirt|ShoulderLine|Placket|Collar)/,/^Bow/,/^(Shoulder_|UpperSleeve|Elbow|Forearm|Cuff)/,/^(Wrist|Hand|Finger)/,/^(Waistband|Pleat)/,/^(Thigh|Calf|Knee|Sock|Sole|Shoe|Ankle)/]
const views=[['全身',160,35,320,965],['顔',237,42,170,172],['髪・胸元',177,45,286,420],['右手',166,467,86,152],['左手',388,467,86,152],['スカート',200,366,240,260],['靴',248,864,140,134]]
let zoom=0,ready=false
$('groups').innerHTML=groups.map((n,i)=>'<label><input type="checkbox" checked id="g'+i+'"> '+n+'</label>').join('')
function load(a){return new Promise((ok,fail)=>{a.img=new Image();a.img.onload=ok;a.img.onerror=fail;a.img.src='data:image/png;base64,'+a.png})}
function canvas(){let c=document.createElement('canvas');c.width=640;c.height=1024;return c.getContext('2d')}
function draw(){
 if(!ready)return
 const visible=canvas(),fill=canvas(),swap=canvas(),idx=$('solo').selectedIndex-1,alt=$('alt').selectedIndex,selected=data.ls[idx]
 let count=0
 for(let l of data.ls){
  if(selected){if(l===selected)visible.drawImage(l.img,l.x,l.y);continue}
  if(l.type==='original'){
   if(!$('g'+l.g).checked||alt===1&&l.g===5&&!l.name.startsWith('Brow')||alt===2&&l.name.startsWith('Lip')||alt>2&&l.g===10)continue
   visible.drawImage(l.img,l.x,l.y);count++
  }else if(l.type==='fill'&&$('under').checked){
   if(l.name.startsWith('Under_Edge_'))continue
   if(l.name.startsWith('Under_Ribbon')&&!$('g8').checked||l.name.includes('TempleBang')&&!$('g1').checked||l.name.includes('CuffLining')&&!$('g9').checked)continue
   if(!$('g5').checked&&/Brow|Iris|Sclera/.test(l.name))continue
   if(!$('g11').checked&&/HemLining|SkirtTop/.test(l.name))continue
   if(alt===1&&/Iris|Sclera/.test(l.name))continue
   fill.drawImage(l.img,l.x,l.y)
  }else if(l.type==='swap'&&alt&&[/^$/, /Closed/,/Teeth|LipOpen|MouthInside|Tongue/,/Palm_/,/Dorsal_/][alt].test(l.name))swap.drawImage(l.img,l.x,l.y)
 }
 if(!selected&&$('under').checked){
  let v=visible.getImageData(0,0,640,1024),f=fill.getImageData(0,0,640,1024)
  for(let i=3;i<v.data.length;i+=4)if(v.data[i])f.data[i]=0
  fill.putImageData(f,0,0);visible.globalCompositeOperation='destination-over';visible.drawImage(fill.canvas,0,0);visible.globalCompositeOperation='source-over'
 }
 visible.drawImage(swap.canvas,0,0)
 let [,x,y,w,h]=views[zoom]
 if(selected){x=selected.x-12;y=selected.y-12;w=selected.img.width+24;h=selected.img.height+24}
 for(let [id,obj] of [['ref',data.src.img],['mix',$('map').checked&&!selected?data.map.img:visible.canvas]]){
  let c=$(id),q=c.getContext('2d');c.width=c.clientWidth*2;c.height=c.clientHeight*2;c.style.backgroundColor=$('bg').value
  let a=Math.min(c.width/w,c.height/h);q.imageSmoothingEnabled=zoom===0&&!selected
  q.drawImage(obj,(c.width-a*w)/2-x*a,(c.height-a*h)/2-y*a,640*a,1024*a)
 }
 $('viewname').textContent=selected?'単独パーツ':$('map').checked?'分割境界':'再合成'
 $('target').textContent=selected?selected.img.width+' × '+selected.img.height+' px　支点候補 '+selected.target:''
 $('note').textContent=selected?selected.name:$('map').checked?'原画由来の136層':count===136&&!alt?'待機の検査結果　RGB差 0 px　α差 0 px':'原画由来 '+count+' / 136 層を表示'
}
function update(){draw()}
function focus(i){zoom=i;$('solo').selectedIndex=0;views.forEach((v,n)=>$('zoom'+n).className=n===i?'active':'');update()}
views.forEach(([name],i)=>{let b=document.createElement('button');b.textContent=name;b.id='zoom'+i;b.onclick=()=>focus(i);$('zooms').append(b)})
for(let l of data.ls){
 l.g=tests.findIndex(r=>r.test(l.name));if(l.g<0&&l.type==='original')throw Error(l.name)
 $('solo').add(new Option(l.name))
}
for(let n of document.querySelectorAll('input,select'))n.onchange=update
$('alt').onchange=()=>{let i=$('alt').selectedIndex;$('map').checked=false;focus(i>2?3:i?1:0)}
$('reset').onclick=()=>{document.querySelectorAll('input').forEach(q=>q.checked=q.id!=='map');$('alt').selectedIndex=0;focus(0)}
window.onresize=update
Promise.all([data.src,data.map,...data.ls].map(load)).then(()=>{ready=true;focus(0)})
</script></html>
