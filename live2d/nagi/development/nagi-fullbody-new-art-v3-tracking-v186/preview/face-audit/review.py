from pathlib import Path
import csv,json,statistics
p=Path(__file__).resolve().parent
def read(k):
 with (p/(k+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
r,e,c,j=map(read,['face','ears','cheek','jaw'])
assert len(e)==len(r)==97 and len(j)==1940
names=['左虹彩X','左虹彩Y','右虹彩X','右虹彩Y','両目中心X','虹彩間隔','鼻X','鼻Y','口X','口Y','顎先X','顎先Y','輪郭76%左X','輪郭76%右X','輪郭76%幅']
labels=names+['下顎左X（76〜85%平均）','下顎右X（76〜85%平均）','頬X（60%）','耳の外縁X']
def val(x):return float(x) if x else None
rows=[]
for n,f in enumerate(r):
 pts=[(val(f['Live2D'+k]),val(f['VR'+k])) for k in names]
 for side in '左右':
  pts.append(tuple(round(statistics.mean(float(z[v+side]) for z in j[n*20:n*20+10]),2) for v in ['v186','VR']))
 cheek=next((x for x in c if int(x['F'])==n and float(x['目から顎までの割合'])==.6),None)
 pts.append((float(cheek['Live2D X']),float(cheek['VR X'])) if cheek else (None,None))
 pts.append((float(e[n]['v186耳外縁X']),float(e[n]['VR耳外縁X'])))
 rows.append(pts)
def step(n,i,k):
 if not n or (n==48 and i==len(labels)-1):return None
 a,b=rows[n-1][i][k],rows[n][i][k]
 return None if None in [a,b] else round(b-a,2)
with (p/'motion.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['F','区間秒','通し秒','部位','v186','VR','差','v186前コマ比','VR前コマ比','移動量差'])
 for n,pts in enumerate(rows):
  for i,(a,b) in enumerate(pts):
   l,h=(step(n,i,k) for k in [0,1])
   label=labels[i]
   if i==18:label=e[n]['測定側']+label
   if i==17 and a!=None:label='画面'+('左' if n<48 else '右')+label
   w.writerow([n,r[n]['区間秒'],r[n]['通し秒'],label,a,b,None if a==None else round(a-b,2),l,h,None if l==None else round(l-h,2)])
page="""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>瀬尾凪 ｜ 顔の左右往復・前後コマ比較</title>
<style>
body{margin:20px auto;max-width:1284px;padding:0 12px;font:15px/1.5 'Yu Gothic UI',sans-serif;color:#172e45;background:#f3f6fa}
h1{font-size:21px;margin:4px 0}nav{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
button,select{font:inherit;border:1px solid #98acbc;background:white;padding:4px 12px;border-radius:5px}button{cursor:pointer}button:hover{background:#007975;color:white}
input{width:100%;accent-color:#007975}canvas{width:100%;display:block}#clock{margin-left:auto}section{display:grid;grid-template-columns:repeat(3,1fr);gap:4px}article{text-align:center;background:white}article:nth-child(2){background:#007975;color:white}
table{border-collapse:collapse;width:100%;background:white;font-variant-numeric:tabular-nums}td,th{text-align:right;padding:3px 9px;border-bottom:1px solid #dce5ed;white-space:nowrap}th{background:#172e45;color:white}td:first-child,th:first-child{text-align:left}td:nth-child(2),td:nth-child(5){color:#007975}td:nth-child(3),td:nth-child(6){color:#b44620}tr:hover{background:#e6f2f1}a{color:#00695c}div{overflow:auto}p{margin:8px 0}
</style>
<h1>瀬尾 凪　顔の左右往復　｜　v186 × VR alpha44</h1>
<nav><button id="prev">← 前</button><button id="next">次 →</button><select id="jump" aria-label="注目時刻"><option value="">注目時刻</option></select><strong id="clock"></strong></nav>
<input id="bar" aria-label="フレーム" type="range" min="0" max="96">
<section>""" + ''.join(f'<article><b id="t{i}"></b><canvas width="836" height="275" id="c{i}"></canvas></article>' for i in range(3))+"""
</section><p>各組の左がv186、右がVR（鼻の移動幅合わせ）。中央が選択中のコマです。左右は画面基準。矢印キーでも操作できます。</p>
<canvas id="main" width="1284" height="528"></canvas>
<p>位置と前コマからの移動量（px）。差はv186 − VR。右・下・幅が広がる向きが正。まばたき中の虹彩、測定できない頬、測定側が切り替わる耳の移動量は空欄です。横髪は評価外です。</p>
<div><table><thead><tr><th>部位</th><th>v186</th><th>VR</th><th>位置差</th><th>v186 移動</th><th>VR 移動</th><th>移動量差</th></tr></thead><tbody id="stats"></tbody></table></div>
<p><a href="motion.csv">全コマの数値</a>　<a href="face-ears.mp4">1/4倍速比較</a>　<a href="review.md">検証条件と出典</a></p>
<footer>瀬尾凪 ／ こまいろ日和・校内くらし試作部　VRM作者 こまいろ日和 / Komairo Hiyori</footer>
<script>
const labels="""+json.dumps(labels,ensure_ascii=False)+""",rows="""+json.dumps(rows,allow_nan=False)+""";
const el=id=>document.getElementById(id),cache={};
for(let n of [0,2,12,24,35,48,60,65,72,79,82,85,92,94,96])el('jump').add(new Option('F'+n+'   '+(n/30).toFixed(3)+' 秒',n))
let current=0
async function paint(id,n,request){
 let canvas=el(id),ctx=canvas.getContext('2d'),big=id==='main';
 ctx.clearRect(0,0,canvas.width,canvas.height)
 if(n<0||n>96)return
 let k=Math.floor(n/10)
 if(!cache[k]){const im=new Image();im.src='view-'+k+'.webp';cache[k]=im}
 const im=cache[k];await im.decode();if(request!==current)return
 ctx.drawImage(im,(n%2)*1284+(big?0:12),Math.floor(n%10/2)*528+(big?0:109),canvas.width,canvas.height,0,0,canvas.width,canvas.height)
}
function go(x){
 let n=current=Math.min(96,Math.max(0,Math.round(Number(x)||0)))
 el('bar').value=n;el('jump').value=n;el('clock').textContent='F'+n+' / 96　'+(n/30).toFixed(3)+' 秒'
 for(let i=0;i<3;i++){let f=n+i-1;el('t'+i).textContent=f<0||f>96?'—':'F'+f+'　'+(f/30).toFixed(3)+' 秒';paint('c'+i,f,n)}
 paint('main',n,n)
 const minus=(a,b)=>a==null||b==null?null:a-b
 el('stats').innerHTML=rows[n].map(([a,b],i)=>{
 let prev=n&&!(n===48&&i===18)?rows[n-1][i]:[null,null],l=minus(a,prev[0]),r=minus(b,prev[1])
 let side=i===18?(n<48?'右':'左'):i===17&&a!=null?(n<48?'左':'右'):''
 return '<tr><td>'+side+labels[i]+'</td>'+[a,b,minus(a,b),l,r,minus(l,r)].map(v=>'<td>'+(v==null?'—':v.toFixed(2))+'</td>').join('')+'</tr>'
 }).join('')
}
el('prev').onclick=()=>go(current-1);el('next').onclick=()=>go(current+1)
el('bar').oninput=e=>go(e.target.value);el('jump').onchange=e=>{if(e.target.value!=='')go(e.target.value)}
window.onkeydown=e=>{if(e.target.tagName!=='SELECT'&&['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();go(current+(e.key==='ArrowLeft'?-1:1))}}
go(location.hash.slice(1)||65)
</script></html>
"""
(p/'review.html').write_text(page,encoding='utf8')
