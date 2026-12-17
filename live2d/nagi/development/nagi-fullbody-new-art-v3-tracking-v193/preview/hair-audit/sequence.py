from pathlib import Path
import cv2 as cv
from PIL import Image,ImageDraw,ImageFont
out=Path(__file__).resolve().parents[1]
def load(folder,v):
 cap=cv.VideoCapture(str(folder/f'turn-v{v}.mp4'))
 return [Image.fromarray(cap.read()[1][:,:,::-1]) for _ in range(97)]
versions=[load(out.parents[1]/out.parent.name.replace('193',str(v))/'preview',v) for v in (192,193)]
regular=ImageFont.truetype('meiryo.ttc',20)
bold=ImageFont.truetype('meiryob.ttc',23)
groups=[('長い横髪',0,(178,435,462,654)),('耳前の毛束',13,(322,250,465,375)),('後ろ髪',45,(144,290,495,421)),('前髪',51,(203,111,457,262)),('光沢の幅',61,(142,115,365,226)),('光沢と耳前',80,(145,125,491,364))]
for page in range(2):
 im=Image.new('RGB',(1470,1600),'#101c29')
 dr=ImageDraw.Draw(im)
 for row,(label,start,box) in enumerate(groups[page*3:page*3+3]):
  y=12+row*530
  dr.text((14,y),label,font=bold,fill='#80e3cb')
  for i,n in enumerate(range(start,start+4)):
   x=136+i*333
   dr.text((x+75,y),'F%d　%.3f 秒'%(n,n/30),font=regular,fill='white')
   for j,seq in enumerate(versions):
    a=seq[n].crop(box)
    scale=min(327/a.width,232/a.height)
    a=a.resize((round(a.width*scale),round(a.height*scale)),Image.Resampling.LANCZOS)
    top=y+39+j*237
    im.paste(a,(x+(327-a.width)//2,top+(232-a.height)//2))
    if not i:dr.text((20,top+95),'v%d'%(192+j),font=bold,fill=['#d3dde8','#80e3cb'][j])
 im.save(out/f'sequence-{page+1}.jpg',quality=96)
