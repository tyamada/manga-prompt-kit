from split import *
from PIL import Image,ImageDraw,ImageFont
im=Image.new('RGB',(1460,1050),'#101d2c')
d=ImageDraw.Draw(im)
def label(x,y,t,s=21,c='#eef5fa',anchor='la'):
 d.text((x,y),t,fill=c,font=ImageFont.truetype('meiryob.ttc' if s>23 else 'meiryo.ttc',s),anchor=anchor)
label(38,20,'凪 v195　前髪の毛先が見える高さ　｜　全97コマ',30)
label(830,27,'● 原画',22,'#ffc95f');label(963,27,'━ 圧縮前',22,'#6fe1cc');label(1148,27,'━ 単体動画',22,'#acb3df')
def load(f):
 with (out/f).open(encoding='utf-8-sig') as fp:return list(csv.DictReader(fp))
r=load('fringe.csv');a=load('pairs.csv')
for i,title in enumerate(names):
 y=86+229*i
 label(38,y,title+'　Y（px）',24)
 x=lambda n:104+13.4*n
 low=265 if not i else 242
 v=lambda z:y+44+(z-low)*4.72
 for b in range(low,low+ (25 if not i else 34),5):
  d.line((95,v(b),1395,v(b)),fill='#2a4056');label(86,v(b),str(b),17,anchor='rm')
 for n in range(0,97,12):
  d.line((x(n),y+39,x(n),y+193),fill='#29374a');label(x(n),y+198,'%.1f'%(n/30),16,anchor='ma')
 for k,c in [('動画','#acb3df'),('圧縮前','#6fe1cc')]:
  last=None
  for z in r[i::4]:
   if not z[k+'先端Y']:last=None;continue
   now=(x(int(z['F'])),v(float(z[k+'先端Y'])))
   if last:d.line([last,now],fill=c,width=3)
   last=now
 for z in a[i::4]:
  if z['F']!=z['原画F'] or not z['原画先端Y']:continue
  X=x(int(z['F']));Y=v(float(z['原画先端Y']))
  d.ellipse((X-4,Y-4,X+4,Y+4),fill='#ffc95f')
label(38,1009,'横軸は秒。下ほど毛先が低い。分離できない点は空欄。短い束の端は眉・まつ毛や隣の束の重なりに影響される。',19)
im.save(out/'height.png')
