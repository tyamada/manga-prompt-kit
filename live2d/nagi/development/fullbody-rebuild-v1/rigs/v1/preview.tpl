<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>瀬尾凪 ｜ リグ v1</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#edf1f6;color:#18354c;font:14px system-ui,sans-serif}main{max-width:1130px;margin:auto;padding:20px}header,nav,.line{display:flex;align-items:center;flex-wrap:wrap;gap:10px}header{justify-content:space-between}h1{font-size:21px;margin:0}small{color:#526c7c}section,aside{background:white;border-radius:14px;padding:16px}article{display:grid;grid-template-columns:1fr 265px;gap:12px;margin:13px 0}button,select{font:inherit;color:inherit;border:1px solid #c7d8df;background:white;border-radius:8px;padding:7px 11px;cursor:pointer}button:hover,button.active{background:#104d65;color:white}svg{display:block;width:100%;height:62vh;min-height:350px}nav{margin-top:14px}input{accent-color:#10776f}#time{width:100%}aside label{display:grid;grid-template-columns:1fr 36px;gap:3px;margin:14px 0}aside input{width:100%;grid-column:1/3}.line{justify-content:space-between}b{font-variant-numeric:tabular-nums}p{line-height:1.7}output{text-align:right}footer{font-size:12px;color:#526c7c}@media(max-width:780px){article{grid-template-columns:1fr}svg{height:53vh}}
</style>
<main><header><h1>瀬尾 凪　リグ比較 v1</h1><small>共通3D骨格 v6　／　30 fps　／　18.9 秒</small></header>
<nav id="clips"></nav>
<article><section>
<div class="line"><b style="color:#3358a2">3Dボーン版　支点</b><select id="view"><option>全身</option><option>右腕・手</option><option>顔</option><option>足元</option></select><b style="color:#007d74">フェーズ3版　支点とワープ</b></div>
<svg id="stage" viewBox="0 0 4200 4100"></svg>
<div class="line"><div><button id="play">再生</button> <button id="prev">−1</button> <button id="next">＋1</button></div><b id="clock"></b></div>
<input type="range" min="0" max="566" value="130" id="time" aria-label="通しフレーム">
<div class="line"><small id="stamp"></small><label><input type="checkbox" id="mesh" checked>ワープ</label><label><input type="checkbox" id="refs">正面原画の観測点</label><label><input type="checkbox" id="extra">髪・衣装</label></div>
</section><aside><div class="line"><b>フェーズ3版の調整</b><button id="reset">戻す</button></div><div id="inputs"></div>
<small>右腕は本人基準。左図は検査済みの動きのままです。右図の調整は保存されません。</small></aside></article>
<footer>CMO3の再読込値を使った支点・格子の仮表示です。線は関節の接続、橙は手指、薄緑は変形範囲、赤紫の丸は読取点のある原画だけに表示する目印です。実画とテクスチャは次工程です。</footer></main>
<script>
const data=/*PAYLOAD*/, $=id=>document.getElementById(id), names=Object.keys(data.links)
const shots=[['待機',0],['あいさつ',15],['説明',105],['お礼',198],['左右の重心移動',287],['顔の左右往復',398],['口の開閉',504]]
let tick=130,timer,edit={}
const controls=[['AngleX','顔の左右',30],['AngleY','顔の上下',30],['AngleZ','頭の傾き',30],['TrimshoulderR','右肩',30],['TrimelbowR','右肘',30],['TrimwristR','右手首',30],['Breath','呼吸',1],['SwinglongHairR0','右の長い横髪',1]]
$('inputs').innerHTML=controls.map(([p,n,r])=>'<label>'+n+'<output id="v'+p+'">0</output><input id="'+p+'" type="range" min="-'+r+'" max="'+r+'" step="'+r/30+'" value="0"></label>').join('')
for(let [p] of controls)$(p).oninput=()=>{edit['Param'+p]=+$(p).value;$('v'+p).value=(+$(p).value).toFixed(1);show(tick)}
function solve(t){
 let J={'-':[0,0,0]},W={}
 for(let [typ,k,parent,p,keys] of data.rig){
  let x=edit[p]??(p.startsWith('ParamPose')?t:p.endsWith('Open')?1:0),l=0,h=keys.length-1
  while(l<h){let m=Math.ceil((l+h)/2);if(keys[m][0]<=x)l=m;else h=m-1}
  let a=keys[l],b=keys[l+1],v=b&&x>a[0]?a.map((z,i)=>z+(b[i]-z)*(x-a[0])/(b[0]-a[0])):a
  if(W[parent]){
   let q=W[parent]; W[k]=[]
   for(let j=1;j<v.length;j+=2){
    let x=2*v[j],y=2*v[j+1],u=x>=1?1:0,w=y>=1?1:0,i=u+w*3;x-=u;y-=w
    W[k].push([0,1].map(d=>(1-y)*((1-x)*q[i][d]+x*q[i+1][d])+y*((1-x)*q[i+3][d]+x*q[i+4][d])))
   }
   continue
  }
  let [rx,ry,r]=J[parent],c=Math.cos(r),s=Math.sin(r),map=(x,y)=>[rx+c*x-s*y,ry+s*x+c*y]
  if(typ=='R')J[k]=[...map(v[1],v[2]),r+v[3]*Math.PI/180]
  else{W[k]=[];for(let i=1;i<v.length;i+=2)W[k].push(map(v[i],v[i+1]))}
 }
 return {J,W}
}
function show(t){
 tick=(t+567)%567;t=tick;$('time').value=t
 let {J,W}=solve(t),idx=$('view').selectedIndex,ref={},row=data.bone[t]
 names.forEach((k,i)=>ref[k]=row.slice(i*2,i*2+2))
 let [x,y,w,h]=[[0,0,2048,4096],[ref.wristR[0]-610,ref.wristR[1]-790,1220,1580],[ref.head[0]-455,ref.head[1]-510,910,915],[480,3000,1088,1090]][idx]
 $('stage').setAttribute('viewBox',[0,0,w*2+80,h].join(' '))
 let out=''
 for(let side of [0,1]){
  let get=k=>side?J['J'+k]:ref[k],stroke=side?'#00766e':'#345996'
  out+='<svg x="'+side*(w+80)+'" width="'+w+'" height="'+h+'" viewBox="'+[x,y,w,h].join(' ')+'"><rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="30" fill="#f5f8fb"/>'
  if(side&&$('mesh').checked)for(let [k,q] of Object.entries(W)){
   if(!$('extra').checked&&/Swing|Belt|Collar/.test(k))continue
   if(/^(Span(thumb|index|middle|ring|little)|EyeAperture|JawAperture|FaceOutlineX)/.test(k))continue
   out+='<path fill="#22a78809" stroke="#4ca697" stroke-width="'+w*.0014+'" d="'+[[0,1,2,5,8,7,6,3,0],[1,4,7],[3,4,5]].map(a=>'M'+a.map(i=>q[i].join(',')).join('L')).join('')+'"/>'
  }
  for(let k of names){
   let parent=data.links[k];if(!parent||parent=='floor'||/gaze|pronation/.test(k))continue
   let [a,b]=get(k),[c,d]=get(parent),hand=/thumb|index|middle|ring|little/.test(k),col=hand?'#ca5d29':stroke
   out+='<path d="M'+a+' '+b+'L'+c+' '+d+'" stroke="'+col+'" stroke-width="'+w*(hand?.0028:.0045)+'"/><circle cx="'+a+'" cy="'+b+'" r="'+w*(hand?.004:.0065)+'" fill="'+col+'"/>'
  }
  if(side&&$('refs').checked)for(let [n,a,b] of data.marks[t]||[]){
   let [c,d]=get(n);out+='<path d="M'+a+' '+b+'L'+c+' '+d+'" stroke="#ae427b" stroke-width="3"/><circle cx="'+a+'" cy="'+b+'" r="12" stroke="#ae427b" stroke-width="4" fill="none"/>'
  }
  out+='</svg>'
 }
 $('stage').innerHTML=out
 $('clock').textContent='F'+t+'　'+(t/30).toFixed(3)+' 秒'
 let i=data.source[t][0]=='idle'?0:shots.findLastIndex(q=>q[1]<=t)
 $('stamp').textContent=shots[i][0]+'　動作内 F'+data.source[t][1]+'　'+(data.source[t][1]/30).toFixed(3)+' 秒'
 shots.forEach((_,j)=>$('b'+j).className=j===i?'active':'')
}
function stop(){clearInterval(timer);timer=null;$('play').textContent='再生'}
shots.forEach(([label,t],i)=>{let b=document.createElement('button');b.id='b'+i;b.textContent=label;b.onclick=()=>{stop();show(t)};$('clips').append(b)})
$('play').onclick=()=>{if(timer)return stop();let t=tick,s=performance.now();$('play').textContent='停止';timer=setInterval(()=>show(t+Math.floor((performance.now()-s)*.03)),30)}
$('time').oninput=()=>{stop();show(+$('time').value)}
$('prev').onclick=()=>{stop();show(tick-1)}
$('next').onclick=()=>{stop();show(tick+1)}
for(let k of ['mesh','extra','view','refs'])$(k).onchange=()=>show(tick)
$('reset').onclick=()=>{edit={};for(let [p] of controls)$(p).value=$('v'+p).value=0;show(tick)}
show(130)
</script></html>
