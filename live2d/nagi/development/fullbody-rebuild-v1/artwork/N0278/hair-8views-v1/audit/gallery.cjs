const fs=require('fs'),assert=require('assert')
function read(n){let [h,...r]=fs.readFileSync(n+'.csv','utf8').trim().split(/\r?\n/);return r.map(s=>Object.fromEntries(h.split(',').map((k,i)=>[k,s.split(',')[i]])))}
let features=read('features'),hair=read('hair'),overlap=read('overlap')
assert(features.length===40&&hair.length===32&&overlap.length===48)
const info=[
'両目が低く、瞳の中心間隔が広い。顎が下がり、口から顎までが長い。横髪の根元が眼尻の高さから水平に始まり、前髪との間に段差が出る。',
'後ろ髪版と髪なし版で頭の中心が左右に分かれる。耳と頬の境界、手前の長い毛束と肩の間に大きな差がある。奥側の毛束も胸の外へ曲がる。',
'鼻先と顎の高さは近いが、眉が高く、耳が後ろへ寄る。前髪が丸く厚く、胸にかかる横髪が前へ張り出す。袖口と靴下の上端が低い。',
'髪なしでは基準より目尻が見える。基準では後ろ髪が耳の後端に重なる。合成では耳前の毛束が離れ、襟から背中の外縁が広がる。',
'後ろ髪の大きな輪郭は近い。基準で隠れる耳が追加版でのぞく。前髪と横髪を後ろ髪より手前に置くと背中に不要な線が出る。',
'耳と顎の見える量に差がある。前髪の先端が丸く前に出る。後ろ髪の毛先と腰の位置が異なり、前髪版では背中が長く見える。',
'髪なしでは鼻・口・耳・脚が画面右寄り。眉が高く、鼻から顎の線がやや立つ。前髪の下端は平らで、眉の見える範囲が狭い。',
'前髪・後ろ髪版で目と口が低め。頬側の横髪が耳から離れ、前髪の根元に角が出る。胸元の長い横髪は位置合わせの影響が大きい。']
const names=['正面','右前45°','右側面','右後45°','背面','左後45°','左側面','左前45°']
const row=a=>'<tr>'+a.map(x=>'<td>'+(x||'—')+'</td>').join('')+'</tr>'
let body='',nav=''
for(const [i,d] of [...new Set(features.map(r=>r.angle))].entries()){
 const A=features.filter(r=>r.angle===d),B=hair.filter(r=>r.angle===d),C=overlap.filter(r=>r.angle===d)
 assert(A.length===5&&B.length===4&&C.length===6)
 for(let suffix of ['','-diff','-raw','-aligned','-legs']) assert(fs.existsSync('angles/'+d+suffix+'.png'))
 const layers=['基準','髪なし','前髪','横髪','後ろ髪']
 const pts=(r,k)=>r[k+'Y']?r[k+'X']+', '+r[k+'Y']:''
 nav+='<a href="#'+d+'">'+names[i]+'</a> '
 body+='<section id="'+d+'"><h2>'+names[i]+'</h2><p>'+info[i]+'</p><a href="angles/'+d+'.png"><img loading="lazy" alt="頭部と全身" src="angles/'+d+'.png"></a><div><table>'+row(['図','瞳1','瞳2','眉','鼻','口','耳1','耳2','顎先','首の肌幅','裾Y','袖口Y','靴下Y','下腿中心X','髪のRGB中央値'])+A.map((r,j)=>{let h=B.find(q=>q.layer===r.layer);return row([layers[j],...['eye1','eye2','brow','nose','mouth','ear1','ear2','chin'].map(k=>pts(r,k)),r.skinWidth215,r.hem,r.cuff,r.sock,r.lowerCenter,h?[h.medianR,h.medianG,h.medianB].join(', '):''])}).join('')+'</table></div><p>髪の差分　橙は基準だけ、緑は合成だけ、紺は共通。下の表から合成全身図を開けます。</p><img loading="lazy" alt="髪の差分と基準原画" src="angles/'+d+'-diff.png"><div><table>'+row(['方法','頭部一致率','首〜胸元一致率','頭部RGB差','首〜胸元RGB差'])+['raw','aligned','legs'].map((m,j)=>{let [a,b]=C.filter(v=>v.mode===m);return row(['<a href="angles/'+d+'-'+m+'.png">'+['そのまま','顔基準','下腿基準'][j]+'</a>',a.iouPercent+'%',b.iouPercent+'%',a.rgbMAE,b.rgbMAE])}).join('')+'</table></div></section>'
}
fs.writeFileSync('index.html','<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>瀬尾凪　待機姿の整合性</title><style>body{margin:auto;max-width:1440px;padding:12px;color:#1c3247;background:#f4f7fb;font:15px/1.7 Meiryo,sans-serif}nav{position:sticky;top:0;background:#163552;padding:12px}a{color:#006269}nav a{color:white;margin-right:14px}section{scroll-margin-top:90px;background:white;padding:14px;margin:18px 0}img{width:100%}div{overflow:auto}table{width:100%;font-size:13px;white-space:nowrap;border-collapse:collapse;text-align:right}td{border:1px solid #c6d5e2;padding:6px}tr:first-child{background:#def0f1}td:first-child{text-align:left}h1{font-size:23px}</style><h1>瀬尾凪　待機姿の8方向比較 v1</h1><p>座標は左上原点の X, Y（px）。顔の点は目視の概算。髪の一致率は髪色領域の共通部分を和集合で割った値です。見えない箇所は測定していません。<a href="README.md">測定条件と限界</a></p><nav>'+nav+'</nav>'+body+'</html>')
