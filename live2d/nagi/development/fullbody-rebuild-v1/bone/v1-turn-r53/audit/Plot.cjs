const fs=require("fs")
const read=n=>fs.readFileSync(n+".csv","utf8").trim().split(/\r?\n/).slice(1).map(s=>s.split(","))
const height=read('height'),track=read('track'),central=read('central'),ranges=read('ranges')
let h='<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>改訂53 毛先の高さ</title><style>body{background:#111b2b;color:#f5f6fa;font:16px system-ui;margin:2% auto;width:min(1000px,94%)}svg{width:100%;background:#192840}td,th{padding:7px;text-align:right}table{width:100%;font-size:14px}button{background:#c4e6ef;border:0;border-radius:4px;padding:5px}a{color:#74e1df}tr:hover{background:#294164}img{width:100%}</style><h1>凪　改訂52　毛先の高さ</h1><p>下に行くほど毛先が低い位置にあります。単位は拡大画像上のpx。R は画面左、L は画面右。下の表で毛束を選択できます。</p><div id="graph"></div><table><tr><th>毛束</th><th>上下幅</th><th>根元の上下幅</th><th>根元からの高さ差の変動</th><th>最大変化 / コマ</th><th>投影長の変動率</th></tr>'
let data={},old={},prior=read('../../v1-turn-r52-audit/track')
for(let r of height){
 let name=r[0],range=ranges.find(a=>a[0]===name)
 old[name]=prior.filter(a=>a[0]===name).map(a=>[+a[1],+a[8]]);data[name]=track.filter(a=>a[0]===name).map(a=>[+a[1],+a[8]])
 h+='<tr><td><button onclick="show(this.textContent)">'+name+'</button></td>'+[5,6,7,8].map(i=>'<td>'+(+r[i]).toFixed(1)+'</td>').join('')+'<td>'+(+range[5]).toFixed(1)+'%</td></tr>'
}
h+='</table><p>長さは本体と毛先の投影経路の合計。動作用メッシュが非表示の両端は除外。中央前髪の丸印は同時刻の原画、橙線は合成画像からの推定値で、どちらも線の重なりにより誤差を含みます。</p><a href="../README.md">調査記録</a>　<a href="sheet.png">全35時点</a><img src="tips.png"><script>const data='+JSON.stringify(data)+',old='+JSON.stringify(old)+',central='+JSON.stringify(central.map(r=>[+r[0],+r[2],+r[4],+r[5]]))+ `
function show(n){
 let p=data[n],center=n==='BangLong_C',y=p.concat(old[n]).map(r=>r[1]),low=Math.floor(Math.min(...y)/10)*10-10,high=Math.ceil(Math.max(...y)/10)*10+10
 let X=k=>60+4.6*k,Y=v=>40+(v-low)*235/(high-low)
 let s='<svg viewBox="0 0 980 320" fill="white"><text x="25" y="24">'+n+'　灰＝改訂52　水色＝改訂53'+(center?'　橙＝合成後の中央前髪　白丸＝原画':'')+'</text>'
 for(let v=low;v<=high;v+=10)s+='<path d="M60 '+Y(v)+'h884" stroke="#374861"/><text x="12" y="'+(Y(v)+5)+'">'+v+'</text>'
 for(let k=0;k<=192;k+=24)s+='<text x="'+(X(k)-10)+'" y="303">'+(k/60).toFixed(1)+'s</text>'
 function line(r,c){s+='<polyline stroke="'+c+'" fill="none" stroke-width="2.6" points="'+r.map(a=>X(a[0])+','+Y(a[1])).join(' ')+'"/>'}
 line(old[n],'#9ba7bb');line(p,'#58e6ed')
 if(center){line(central.filter(r=>r[0]>1&&r[3]).map(r=>[r[0],r[3]]),'#ffad61');for(let r of central)if(!r[1])s+='<circle r="3" cx="'+X(r[0])+'" cy="'+Y(r[2])+'"/>'}
 document.getElementById("graph").innerHTML=s+'</svg>'
}
show('ShortSide_R')</script></html>`
fs.writeFileSync('index.html',h)
new Function(h.split('<script>')[1].split('</script>')[0])
