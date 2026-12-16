import csv,sys,subprocess
import cv2 as cv,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
here=Path(__file__).resolve().parent
tmp=Path(sys.argv[1])
old=here.parents[2]/'nagi-fullbody-new-art-v3-tracking-v181/preview'
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
a,b=[np.memmap(Path(x)/'compare'/('continuity-v'+x[-3:]+'.rgb'),mode='r',dtype='uint8',shape=(567,960,640,3))[398:495] for x in sys.argv[2:]]
audit={int(r['F']):r for r in rows(old/'turn-audit/frames.csv')}
nose=np.array([[int(audit[i]['動画鼻'+k]) for k in 'XY'] for i in range(97)])
chin=np.array([[int(r['181顎'+k]) for k in 'XY'] for r in rows(old/'contours.csv') if r['対象']=='全編'])
eyes=[r for r in rows(here.parent/'eye-height.csv') if r['対象']=='continuity MP4']
p=np.load(tmp/'projected.npy')
angles=np.load(tmp/'angles.npy')
assert len(eyes)==len(chin)==97 and np.ptp(p[:,:,1],axis=0).max()<.001
with (here/'motion.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['F','秒','通し秒','入力','振幅合わせ度','凪左目Y','凪右目Y','凪鼻X','凪鼻Y','鼻注記','凪顎X','凪顎Y']+[mode+part+axis for mode in ['同値','振幅合わせ'] for part in ['左目','右目','鼻','顎'] for axis in 'XY'])
 for i,(x,y) in enumerate(nose):
  roi=np.s_[i,151:163,x//2+153:x//2+168]
  assert np.array_equal(a[roi],b[roi]) and np.array_equal(a[i,167:192],b[i,167:192])
  w.writerow([i,f'{i/30:.3f}',f'{(398+i)/30:.3f}',*angles[[i,i+97]].round(4),eyes[i]['v182左Y'],eyes[i]['v182右Y'],x,y,audit[i]['鼻の線'],*chin[i],*(p[[i,i+97]]+[124,96]).ravel().round(2)])
series=[nose[:,0]-324,p[97:,2,0]-200,p[:97,2,0]-200]
colors=['#ad462f','#007572','#5362a5']
navy='#172e45'
fonts={n:ImageFont.truetype('meiryob.ttc',n) for n in (14,16,18,21,24)}
def text(x,y,s,n=18,c=navy,anchor='lm'):draw.text((x,y),s,font=fonts[n],fill=c,anchor=anchor)
base=Image.new('RGB',(1240,720),'#f4f7f9')
draw=ImageDraw.Draw(base)
draw.rectangle((0,0,1240,55),fill=navy)
text(22,28,'顔の左右往復   /   鼻先と目の高さ',24,'white')
for j,title in enumerate(['瀬尾 凪   v182   ｜   通し動画','3D   ｜   鼻の振れ幅を合わせる','3D   ｜   顔向きの入力値を度に換算']):
 x=10+410*j
 draw.rectangle((x,65,x+399,102),fill=colors[j]);text(x+200,84,title,18,'white','mm')
text(22,519,'鼻の横移動   （px）',18)
text(1214,519,'正面を 0 とし、画面右が ＋   ｜   3D は正投影・水平回転のみ',16,navy,'rm')
def X(i):return 78+int(i*11.75)
def Y(x):return 607-round(x*.76)
for h in [-75,0,75]:
 draw.line((X(0),Y(h),X(96),Y(h)),fill='#b6c5d3')
 text(62,Y(h),f'{h:+d}' if h else '0',14,navy,'rm')
for i in range(0,97,12):
 draw.line((X(i),540,X(i),674),fill='#dae1e9')
 text(X(i),693,f'{i/30:.1f} s',14,navy,'mm')
for s,c in reversed(list(zip(series,colors))):
 draw.line([(X(i),Y(v)) for i,v in enumerate(s)],fill=c,width=3)
video=here/'turn-3d.mp4'
proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1240x720','-r','30','-i','-','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',str(video)],stdin=subprocess.PIPE)
cap=cv.VideoCapture(str(here.parent/'continuity-v182-ritsu.mp4'))
patches=[]
for frame in range(495):
 ok,im=cap.read();assert ok
 if frame<398:continue
 i=frame-398
 pic=base.copy();draw=ImageDraw.Draw(pic)
 text(1215,28,f'F{i:02}      {i/30:.3f} s      /      通し {(398+i)/30:.3f} s',21,'white','rm')
 left=cv.resize(im[:384,160:480],(640,768),interpolation=cv.INTER_LANCZOS4)[96:456,124:524]
 draw.line((X(i),538,X(i),675),fill=navy,width=2)
 for j,face in enumerate([left,cv.imread(str(tmp/f'{97+i}.png')),cv.imread(str(tmp/f'{i}.png'))]):
  x=10+410*j
  pic.paste(Image.fromarray(face[:,:,::-1]),(x,103))
  for k in [0,378]:draw.line((x+k,284,x+k+21,284),fill=colors[j],width=3)
  v=series[j][i]
  text(x+200,481,('鼻の線' if not j else f'{angles[i+97*(2-j)]:+.1f}°   鼻先')+f'   {v:+.1f} px',18,colors[j],'mm')
  draw.ellipse((X(i)-5,Y(v)-5,X(i)+5,Y(v)+5),fill=colors[j],outline='white')
 if i==72:pic.save(here/'overview.png')
 if i in [19,21,24,27,28,50,51,52,53,54,90,91,92,93,94]:
  x=140 if i<30 else 213
  patch=cv.resize(left[193:243,x-30:x+30],(210,175),interpolation=cv.INTER_CUBIC)
  patch=cv.copyMakeBorder(patch,28,0,0,0,cv.BORDER_CONSTANT,value=(69,46,23))
  cv.putText(patch,f'F{i}   {i/30:.3f} s',(8,20),0,.54,(255,255,255),1,cv.LINE_AA)
  patches.append(patch)
 proc.stdin.write(pic.tobytes())
proc.stdin.close();assert proc.wait()==0
cv.imwrite(str(here/'nose.png'),np.vstack([np.hstack(patches[i:i+5]) for i in [0,5,10]]))
cap=cv.VideoCapture(str(video));assert cap.get(cv.CAP_PROP_FPS)==30
assert sum(cap.read()[0] for _ in range(98))==97
