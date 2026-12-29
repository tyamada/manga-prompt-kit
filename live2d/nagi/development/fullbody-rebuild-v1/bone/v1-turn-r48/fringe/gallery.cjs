const fs=require("fs")
function read(name){const [h,...r]=fs.readFileSync(name+'.csv','utf8').trim().split(/\r?\n/);return r.map(row=>Object.fromEntries(row.split(',').map((x,i)=>[h.split(',')[i],isNaN(+x)?x:+x])))}
const a=read('contours'),l=read('locks'),avg=(s,k)=>(s.reduce((n,r)=>n+r[k],0)/s.length).toFixed(2)

if(a.length!==193||l.length!==1158)throw Error()
for(let i=0;i<=192;i++)if(!fs.existsSync('views/'+i+'.png')||a[i].half!==i)throw Error()
fs.writeFileSync('index.html',`<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>瀬尾凪｜改訂48 前髪の比較</title>
<style>body{max-width:1362px;margin:2vh auto;background:#102337;color:white;font:16px/1.65 system-ui;padding:0 1%}h1{font-size:20px}img,input{width:100%}input{accent-color:#90e2ce}button{background:#29435d;color:white;border:0;border-radius:5px;padding:8px;margin:3px;cursor:pointer}button:hover{background:#126557}a,output{color:#90e2ce}small{color:#c5d7e5}p{margin:7px 0}</style>
<h1>瀬尾凪　改訂48　／　前髪の輪郭と細い毛束</h1>
<img id="pic" alt="正面原画、改訂48、輪郭の重ね合わせ"><input id="seek" type="range" min="0" max="192" value="100" aria-label="半コマ送り">
<button onclick="go(k-2)">前のコマ</button><button onclick="go(k-1)">−½</button><button onclick="go(k+1)">＋½</button><button onclick="go(k+2)">次のコマ</button><button onclick="exact(-1)">前の原画</button><button onclick="exact(1)">次の原画</button>　<output id="stamp"></output>
<p id="info"></p><p id="zones"></p><p id="marks">注目時刻　</p>
<small>幅と距離は拡大描画の画素数。幅の「—」は独立した束として計測できない場合。位置調整後は中央の束の横ずれを除いた比較値。右上の図は位置調整前で白が重なる部分。前髪と眉・まぶたが接する箇所には判別の誤差あり。<br><a href="contours.csv">輪郭の測定値</a>　<a href="locks.csv">各束の幅</a>　<a href="highlights.png">改訂47・48の比較</a>　<a href="fringe.mp4">比較動画</a></small>
<script>
const data=${JSON.stringify(a)},before=${JSON.stringify(read("../../v1-turn-r47/fringe/contours"))}
let k=100
function go(i){
 k=Math.max(0,Math.min(192,i));seek.value=k;pic.src='views/'+k+'.png'
 const r=data[k]
 document.getElementById("zones").textContent=["leftOuter","leftInner","main","right"].map((s,j)=>["左外側","左内側","中央","右"][j]+" "+before[k]["raw_"+s]+" → "+r["raw_"+s]+" px").join("　｜　")
 stamp.textContent=(k/60).toFixed(3)+' 秒　'+(k/2)+' / 96　'+(r.offsetFrames?'参照原画 '+(r.offsetFrames>0?'+':'')+r.offsetFrames+' コマ':'同時刻原画')
 info.textContent='前髪全体の輪郭差（改訂47 → 48） '+before[k].raw_all+' → '+r.raw_all+' px　｜　中央束の横ずれ '+r.dx+' px（右が正）　｜　位置調整後 '+r.aligned_all+' px　｜　前の半コマとの差 '+(k?r.step_all+' px':'—')
}
function exact(d){let t=k+d;while(data[t]&&data[t].offsetFrames)t+=d;go(t)}
for(let i of [0,28,46,64,66,97,100,140,144,163,188,190]){let n=document.createElement('button');n.textContent=(i/60).toFixed(3)+' 秒';n.onclick=()=>go(i);marks.append(n)}
seek.oninput=()=>go(+seek.value)
document.onkeydown=e=>{if(e.target!==seek&&['ArrowLeft','ArrowRight'].includes(e.key))go(k+(e.key==='ArrowLeft'?-1:1))}
go(location.hash?+location.hash.slice(1):100)</script></html>`)
