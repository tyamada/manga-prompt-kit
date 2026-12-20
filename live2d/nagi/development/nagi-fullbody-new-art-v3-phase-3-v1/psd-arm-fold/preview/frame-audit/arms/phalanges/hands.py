from pathlib import Path
import csv, numpy as np
from PIL import Image, ImageDraw, ImageFont
folder=Path(__file__).resolve().parent
__file__=str(folder.parent/'compare.py')
exec(Path(__file__).read_text(encoding='utf8').split('def write(')[0])
def read(n):return list(csv.reader((folder/(n+'.csv')).read_text(encoding='utf-8-sig').splitlines()))[1:]
hand=read('fingers')
ph=read('segments')
x=np.array([r[6:9]for r in read('motion')],float).reshape(567,2,5,3)
old=np.array([r[6:9]for r in read('../digits/motion')],float).reshape(x.shape)
page=Image.new('RGB',(1200,820),'#edf2f7')
draw=ImageDraw.Draw(page)
def label(a,b,t,size=20,color='#193350'):
 draw.text((a,b),t,fill=color,font=ImageFont.truetype('meiryo.ttc',size),anchor='lm')
label(20,30,'瀬尾凪    /    フェーズ3 v1     指節の動きと肘の推定',26)
label(20,68,'灰  前回の中指までの骨格      青緑  今回の骨格      橙の輪  原画の目視点      紫  袖の折れ目',18)
for i,(f,a,b,title) in enumerate([(54,45,244,'手振り 1.300 秒'),(122,86,382,'説明 0.567 秒'),(225,181,334,'お礼 0.900 秒'),(74,1,278,'手振り 1.967 秒  補間'),(130,111,279,'説明 0.833 秒'),(225,190,455,'お礼 0.900 秒')]):
 u=14+395*(i%3);y=120+356*(i//3)
 rf=73 if f==74 else f
 im=Image.fromarray(norm(refs[rf][0][1],phase(rf))[b:b+135,a:a+170,::-1]).resize((374,297),Image.Resampling.LANCZOS)
 page.paste(im,(u,y))
 label(u,y-18,title+('  原画 F73' if f==74 else '   F'+str(f)))
 def xy(pt):return tuple((np.array(pt[:2],float)-[a,b])*2.2+[u,y])
 def circle(pt,c,r=6):
  h,k=xy(pt);draw.ellipse((h-r,k-r,h+r,k+r),outline=c,width=2)
 if i==2:
  r=next(r for r in read('bow-center')if r[0]=='225')
  circle(r[5:7],'#8232aa',10);circle(r[7:9],'#e06b13',9)
  for val,c in [(old,'#798696'),(x,'#008277')]:
   e=val[f,0,1]
   draw.line([xy(e+.4*(v-e))for v in val[f,0,:3]],fill=c,width=3)
   circle(e,c,4)
  continue
 draw.line([xy(v) for v in old[f,0,2:]],fill='#808898',width=4)
 for r in hand[f*10:f*10+5]:
  draw.line([xy(x[f,0,2]),xy(r[5:7])]+[xy(w[7:9])for w in ph[f*28:f*28+14] if w[4]==r[4]],fill='#007876',width=3)
  circle(r[8:10],'#007876',3)
  if r[-1]:circle(r[-4:-2],'#da6019')
page.save(folder/'hands.png')

page=Image.new('RGB',(1000,640),'#edf2f7')
draw=ImageDraw.Draw(page)
label(20,32,'お礼  1.400 秒     /     正面原画から生成した左右斜めの補助絵',25)
label(20,69,'橙の輪  補助絵の目視点      灰  前回      青緑  調整後     （肩を重ねて比較）',18)
aux=Image.open(folder/'oblique.png').convert('RGB')
for s,(a,c) in enumerate([(165,350),(936,1186)]):
 u=20+490*s;y=100;b=212
 page.paste(aux.crop((a,b,a+470,b+472)),(u,y))
 sel=read('oblique')[s*2:s*2+2]
 for j,color in [(4,'#798696'),(6,'#007876')]:
  points=[(c-a+u,289-b+y)]+[(float(r[j])-a+u,float(r[j+1])-b+y) for r in sel]
  draw.line(points,fill=color,width=4)
  for h,k in points:draw.ellipse((h-4,k-4,h+4,k+4),fill=color)
 for r in sel:
  h,k=float(r[2])-a+u,float(r[3])-b+y
  draw.ellipse((h-9,k-9,h+9,k+9),outline='#da6019',width=3)
 label(u,600,('本人右腕','本人左腕')[s]+'    手首の差   %.1f → %.1f px相当'%(float(sel[1][8]),float(sel[1][9])),18)
page.save(folder/'bow.png')
