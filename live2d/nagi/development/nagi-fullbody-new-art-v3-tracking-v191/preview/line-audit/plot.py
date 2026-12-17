from PIL import Image,ImageDraw,ImageFont
import numpy as np,csv
from pathlib import Path
p=Path(__file__).resolve().parent
def load(folder):
 r=list(csv.DictReader((folder/'frames.csv').open(encoding='utf-8-sig')))
 return np.array([[float(t[key+kind]) for key in ['原画または補間','動画'] for kind in ['上横幅','上角度']] for t in r]).reshape(97,2,2,2)
a=load(p.parents[2]/'nagi-fullbody-new-art-v3-tracking-v190/preview/line-audit')
b=load(p)
im=Image.new('RGB',(1600,1120),'#f1f4fa')
d=ImageDraw.Draw(im)
fonts=[ImageFont.truetype(face,size) for face,size in [('meiryo.ttc',18),('meiryob.ttc',24),('meiryob.ttc',36)]]
ink='#142944'
def label(x,y,msg,c=ink,s=0,anchor='lt'):
 d.text((x,y),msg,font=fonts[s],fill=c,anchor=anchor)
label(50,40,'瀬尾 凪　／　目の線画と顔向き',s=2)
label(52,104,'単体動画　30 fps　｜　原画のないコマは前後の値を直線で補間　｜　角度は目尻上がりが正')
colors=['#a35105','#97a5bd','#007d79']
for i,name in enumerate(['原画','v190','v191']):
 x=1050+175*i
 d.line((x,59,x+44,59),fill=colors[i],width=5)
 label(x+52,45,name,colors[i],1)
for side in range(2):
 for f in range(2):
  l,t=40+side*772,165+f*453
  d.rounded_rectangle((l,t,l+750,t+426),18,fill='white')
  label(l+25,t+22,'画面'+'左右'[side]+'    /    '+['上まぶたの横幅  (px)','上まぶたの角度  (°)'][f],s=1)
  X=lambda n:l+64+n*6.8
  Y=lambda v:t+363-(v-[10,-10][f])*[4.55,7.6][f]
  for n in [0,15,30,45,60,75,90,96]:
   d.line((X(n),67+t,X(n),t+363),fill='#e2eaf3')
   label(X(n),t+377,f'{n/30:.1f}',anchor='mt')
  for v in (range(10,71,10) if f==0 else range(-10,31,10)):
   d.line((X(0),Y(v),X(96),Y(v)),fill='#b4c2d2' if v==0 else '#e2eaf3')
   label(l+52,Y(v),str(v),anchor='rm')
  for i,arr in [(1,a[:,side,1,f]),(0,a[:,side,0,f]),(2,b[:,side,1,f])]:
   d.line([(X(n),Y(v)) for n,v in enumerate(arr)],fill=colors[i],width=[3,3,4][i])
label(45,1078,'横軸　区間秒　　幅は目頭と目尻の暗線から推定。髪と重なる角度では検出範囲が変動する。')
im.save(p/'trend.png')
