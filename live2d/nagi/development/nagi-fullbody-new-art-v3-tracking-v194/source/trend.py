"""Compare local changes against the original key times and v193."""
from pathlib import Path
import csv
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parents[1]/'preview'
prev=p.parents[1]/p.parent.name.replace('194','193')/'preview'
def read(d,f):
 with (d/'hair-recheck'/f).open(encoding='utf-8-sig') as src:return list(csv.DictReader(src))
def series(d,tag):
 a=read(d,'width.csv')
 return {int(r['F']):float(r['圧縮前'+tag]) for r in a}
def colors(d):
 return {int(r['F']):float(r['圧縮前で前から色変化%'] or 0) for r in read(d,'steps.csv') if r['部位']=='耳と頬右'}
im=Image.new('RGB',(1440,960),'#111d2a');draw=ImageDraw.Draw(im)
def txt(x,y,t,size=22,color='#eef6fd',anchor='la'):
 draw.text((x,y),t,font=ImageFont.truetype('meiryob.ttc' if size>23 else 'meiryo.ttc',size),fill=color,anchor=anchor)
txt(42,23,'瀬尾凪　顔の左右往復　｜　修正前後の動きと原画',31)
palette=['#afbad2','#5fe0d2','#ffc575']
for i,key in enumerate(['v193','v194','原画']):
 x=905+i*161
 draw.ellipse((x,37,x+14,51),fill=palette[i]);txt(x+23,26,key,23,palette[i])
for i,(title,tag,start,stop) in enumerate([('後ろ髪の幅（px）','上幅',41,53),('右耳・頬の色変化率（%）',None,78,85),('前髪中央の横位置（px）','前髪中央X',90,96),('前髪の最暗色境界の面積率（%）','前髪の最暗境界%',90,96)]):
 x=42+i%2*701;y=100+i//2*397
 draw.rounded_rectangle((x,y,x+655,y+372),13,fill='#1a2b3d')
 txt(x+22,y+15,title,25)
 data=[series(d,tag) if tag else colors(d) for d in (prev,p)]
 if tag:
  a={}
  for r in read(p,'width.csv'):
   if r['F']==r['原画F']:a.setdefault(int(r['F']),float(r['原画'+tag]))
  data.append(a)
 values=[z for d in data for n,z in d.items() if start<=n<=stop]
 lo=int(min(values))-2;hi=int(max(values))+3
 X=lambda n:x+78+535*(n-start)/(stop-start)
 Y=lambda v:y+291-206*(v-lo)/(hi-lo)
 for m in range(5):
  z=lo+(hi-lo)*m/4
  draw.line((x+64,Y(z),x+625,Y(z)),fill='#37495e')
  txt(x+55,Y(z),f'{z:g}',16,anchor='rm')
 for j,d in enumerate(data):
  pts=[(X(n),Y(d[n])) for n in range(start,stop+1) if n in d]
  if j<2:draw.line(pts,fill=palette[j],width=4)
  for a,b in pts:
   rad=[6,4,7][j];draw.ellipse((a-rad,b-rad,a+rad,b+rad),fill=palette[j])
 for n in range(start,stop+1,2 if stop-start>9 else 1):
  txt(X(n),y+310,f'F{n}',17,anchor='ma');txt(X(n),y+334,f'{n/30:.3f}',15,'#becbe1','ma')
txt(45,905,'単体動画の時刻（秒）　｜　圧縮前の描画で計測。右上は前のコマからの変化。原画は指定時刻の点のみ表示。',21)
im.save(p/'trend.png')
