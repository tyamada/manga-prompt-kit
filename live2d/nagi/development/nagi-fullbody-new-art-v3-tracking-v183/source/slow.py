"""Slow comparison using the CC0 reference rendered for v182."""
import sys,csv,subprocess
from pathlib import Path
import numpy as np,cv2 as cv
from PIL import Image,ImageDraw,ImageFont
out=Path(__file__).resolve().parents[1]/'preview'
ref=out.parents[1]/'nagi-fullbody-new-art-v3-tracking-v182/preview/turn-3d'
cap=cv.VideoCapture(str(ref/'turn-3d.mp4'))
old,now=[np.memmap(Path(p)/'compare'/('continuity-v'+p[-3:]+'.rgb'),mode='r',dtype='uint8',shape=(567,960,640,3))[398:495] for p in sys.argv[1:]]
r=list(csv.DictReader((out/'nose.csv').open(encoding='utf-8-sig')))
series=[np.array([float(row[k]) for row in r])-324 for k in ['v182線X','通しCoreX','3D鼻先X']]
navy='#1b3148'
colors=['#a6492b','#00776d','#5361a2']
base=Image.new('RGB',(1296,720),'#f3f6fa')
draw=ImageDraw.Draw(base)
fonts={n:ImageFont.truetype('meiryob.ttc',n) for n in [14,17,20,23]}
def txt(x,y,s,n=17,col=navy,anchor='lm'):draw.text((x,y),s,font=fonts[n],fill=col,anchor=anchor)
draw.rectangle((0,0,1296,52),fill=navy)
txt(20,26,'顔の左右往復    /    鼻の動き     ¼ 倍速',23,'white')
for j,title in enumerate(['v182    調整前','v183    調整後','3D    振れ幅を合わせた参考映像']):
 x=12+426*j
 draw.rectangle((x,62,x+419,101),fill=colors[j])
 txt(x+210,82,title,20,'white','mm')
txt(20,504,'鼻の横移動（px）',17)
txt(1270,504,'正面を 0 とし、右が ＋   ｜   凪は鼻の線、3D は鼻先の位置',17,navy,'rm')
def X(i):return 72+int(i*12.25)
def Y(v):return 603-round(v*.85)
for h in [-75,0,75]:
 draw.line((X(0),Y(h),X(96),Y(h)),fill='#bbcad7')
 txt(58,Y(h),str(h),14,navy,'rm')
for i in range(0,97,12):
 draw.line((X(i),530,X(i),676),fill='#c8d5e3')
 txt(X(i),695,f'{i/30:.1f} s',14,navy,'mm')
for j in [2,0,1]:
 draw.line([(X(i),Y(y)) for i,y in enumerate(series[j])],fill=colors[j],width=4 if j==1 else 2)
movie=out/'nose-slow.mp4'
proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1296x720','-r','15/2','-i','-','-vf','fps=30','-c:v','libx264','-crf','13','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],stdin=subprocess.PIPE)
for i in range(97):
 ok,im=cap.read();assert ok
 pic=base.copy();draw=ImageDraw.Draw(pic)
 txt(1272,26,f'F{i:02}      {i/30:.3f} s     /     通し {(398+i)/30:.3f} s',20,'white','rm')
 draw.line((X(i),530,X(i),676),fill=navy,width=2)
 for j,face in enumerate([old[i,115:195,272:372],now[i,115:195,272:372],im[237:397,520:720,::-1]]):
  x=12+j*426
  pic.paste(Image.fromarray(cv.resize(face,(420,336),interpolation=cv.INTER_CUBIC)),(x,102))
  y=series[j][i]
  txt(x+210,460,f'{y:+.1f} px',20,colors[j],'mm')
  draw.ellipse((X(i)-5,Y(y)-5,X(i)+5,Y(y)+5),fill=colors[j],outline='white')
 if i==53:pic.save(out/'nose-trajectory.png')
 proc.stdin.write(pic.tobytes())
proc.stdin.close();assert proc.wait()==0
cap=cv.VideoCapture(str(movie));assert sum(cap.read()[0] for _ in range(389))==388
