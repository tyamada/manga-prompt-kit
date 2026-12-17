from PIL import Image,ImageDraw,ImageFont
import numpy as np,csv
from pathlib import Path
p=Path(__file__).resolve().parent
old=p.parents[2]/'nagi-fullbody-new-art-v3-tracking-v191/preview/hair-audit'
def load(folder):
 return list(csv.DictReader((folder/'frames.csv').open(encoding='utf-8-sig')))
a,b=map(load,[old,p])
art=[n for n,r in enumerate(a) if '/' not in r['参照F']]
im=Image.new('RGB',(1560,1200),'#edf1f7')
d=ImageDraw.Draw(im)
fonts=[ImageFont.truetype(face,size) for face,size in [('meiryo.ttc',18),('meiryob.ttc',24),('meiryob.ttc',36)]]
ink='#162c46'
def label(x,y,msg,c=ink,s=0,anchor='lt'):
 d.text((x,y),msg,font=fonts[s],fill=c,anchor=anchor)
label(44,38,'瀬尾 凪　／　髪の動き',s=2)
label(46,101,'単体動画　30 fps　｜　原画の点の間は時間で直線補間　｜　右に動くと X が増加')
colors=['#b84e13','#8396b4','#007e76']
for i,name in enumerate(['原画','v191','v192']):
 x=1000+175*i
 d.line((x,59,x+44,59),fill=colors[i],width=5)
 label(x+52,45,name,colors[i],1)
for side in range(2):
 for f in range(3):
  l,t=35+side*754,154+f*336
  d.rounded_rectangle((l,t,l+732,t+316),18,fill='white')
  key=['後髪'+'左右'[side]+'段差','左右'[side]+'襟X','左右'[side]+'毛先近傍X'][f]
  label(l+25,t+22,'画面'+'左右'[side]+'    /    '+['後ろ髪の段差','横髪の中心 X・襟元','横髪の中心 X・毛先手前'][f]+'  (px)',s=1)
  tracks=[np.array([float(r[tag+key]) for r in rows]) for rows,tag in [(a,'原画または補間'),(a,'単体'),(b,'単体')]]
  step=[5,20,10][f];lo=np.floor(np.min(tracks)/step)*step;hi=np.ceil(np.max(tracks)/step)*step
  X=lambda n:l+63+n*6.6
  Y=lambda v:t+259-(v-lo)*184/(hi-lo)
  for n in [0,15,30,45,60,75,90,96]:
   d.line((X(n),73+t,X(n),t+260),fill='#e2eaf3')
   label(X(n),t+272,f'{n/30:.1f}',anchor='mt')
  for val in np.arange(lo,hi+1,step):
   d.line((X(0),Y(val),X(96),Y(val)),fill='#d4dce8')
   label(l+52,Y(val),str(int(val)),anchor='rm')
  for i in [1,0,2]:
   d.line([(X(n),Y(val)) for n,val in enumerate(tracks[i])],fill=colors[i],width=[2,3,4][i])
  for n in art:
   x,y=X(n),Y(tracks[0][n]);d.ellipse((x-3,y-3,x+3,y+3),fill=colors[0])
label(45,1162,'横軸は区間秒。段差は肩上で縦に10 px離れた2点の外縁の最大水平距離。各パネルで縦軸の範囲は異なる。')
im.save(p/'trend.png')
