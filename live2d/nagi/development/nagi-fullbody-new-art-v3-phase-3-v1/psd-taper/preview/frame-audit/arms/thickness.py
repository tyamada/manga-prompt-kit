from pathlib import Path
import sys,csv,cv2 as cv,numpy as np
from PIL import Image,ImageDraw,ImageFont
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parents[4]/'nagi-fullbody-new-art-v3-tracking-v179/preview/continuity-audit'))
from audit import refs,art,phase
def pic(i):
 p=refs[i][0][1]
 if p.parent.name=='art' and p.parent.parent.name=='nagi-fullbody-new-art-v3':
    im=cv.imread(str(p),-1).astype(float)
    return np.uint8(np.rint(im[:,:,:3]*im[:,:,3:]/255+np.array([248,245,244])*(1-im[:,:,3:]/255)))
 return cv.warpAffine(art(p,phase(i)),np.float32([[16/15,0,-64/3],[0,16/15,0]]),(640,1024),borderValue=(248,245,244))
with (d/'arm-depth.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))[1:]
canvas=Image.new('RGB',(1100,1500),'#121c30')
draw=ImageDraw.Draw(canvas)
font=lambda n:ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc',n)
large,small=font(25),font(19)
draw.text((24,16),'袖の太さの変化   ／   原画とフェーズ3 v1',font=large)
draw.text((24,58),'左から原画・今回。数値は袖の断面幅（px）。上腕は肩から肘、前腕は肘から手首の順。',font=small,fill='#a8bfdd')
cap=cv.VideoCapture(str(d.parents[1]/'psd.mp4'))
for j,(i,x,y,side) in enumerate([(46,121,222,'左'),(130,108,220,'左'),(225,291,248,'右'),(324,300,237,'右')]):
 cap.set(cv.CAP_PROP_POS_FRAMES,i)
 now=cap.read()[1][80:,:640]
 top=111+j*343
 draw.line((20,top,1080,top),fill='#42526a')
 for k,p in enumerate([pic(i),now]):
    patch=Image.fromarray(p[y:y+264,x:x+202,::-1]).resize((246,320),Image.Resampling.LANCZOS)
    canvas.paste(patch,(20+k*250,top+11))
 for m,part in enumerate(['上腕','前腕']):
    a=next(r for r in rows if int(r[0])==i and r[6]==side and r[7]==part)
    if not m:draw.text((552,top+17),f'{a[1]}   {float(a[2]):.3f} 秒   画面{side}',font=large)
    yy=top+70+m*126
    draw.text((552,yy),part,font=small,fill='#bcd0ed')
    for k,color in enumerate(['#ffc68e','#7fe3d3']):
        widths=list(map(float,a[13+8*k:16+8*k]))
        line=[(760+h*130,yy+98-v) for h,v in enumerate(widths)]
        draw.line(line,fill=color,width=3)
        for u,v in line:draw.ellipse((u-4,v-4,u+4,v+4),fill=color)
        draw.text((552,yy+31+k*32),('原画  ' if not k else '今回  ')+' → '.join(str(round(v)) for v in widths),font=small,fill=color)
canvas.save(d/'thickness.png')
