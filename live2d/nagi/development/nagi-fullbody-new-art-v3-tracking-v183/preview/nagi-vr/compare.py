from pathlib import Path
import sys,json,csv,subprocess
import cv2 as cv,numpy as np
from PIL import Image,ImageDraw,ImageFont
here=Path(__file__).resolve().parent
tmp=Path(sys.argv[1])
motion=json.loads((tmp/'motion.json').read_text())
scale=motion['scale']
data=np.loadtxt(tmp/'metrics.csv',delimiter=',',usecols=range(1,16)).reshape(3,97,15)
assert np.all(data[:,:,0]==np.arange(97)) and np.max(data[:,:,-4:])==0
def table(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
nose=table(here.parent/'nose.csv')
def output(file,w,h,fps=30):
 return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-vf','fps=30','-pix_fmt','yuv420p','-c:v','libx264','-crf','14','-movflags','+faststart',str(here/file)],stdin=subprocess.PIPE)
def finish(pipe):
 pipe.stdin.close()
 assert pipe.wait()==0
def read(v):
 path=here.parent/('turn-v183.mp4' if v=='turn' else 'continuity-v183-ritsu.mp4')
 cap=cv.VideoCapture(str(path))
 if v!='turn':
  for _ in range(398):assert cap.grab()
 images=[]
 for i in range(97):
  ok,im=cap.read();assert ok
  if v!='turn':im=cv.resize(im[:384,160:480],(640,768),interpolation=cv.INTER_LANCZOS4)
  images.append(im)
 return images
def metrics(im,i,template,mode):
 b,g,r=im.astype('int16').transpose(2,0,1)
 mask=((g>193)&(r-g>13)&(r>225)&(b<231)).astype('uint8')
 mask[:296]=0;mask[387:]=0
 mask=cv.morphologyEx(mask,cv.MORPH_OPEN,np.ones((5,5),np.uint8))
 count,lab,_,_=cv.connectedComponentsWithStats(mask)
 j=1+np.argmax([np.sum(lab[308:335,245:410]==k) for k in range(1,count)])
 m=lab==j
 y=767-np.argmax(m[::-1],axis=0);y[~m.any(0)]=0
 y=np.median(np.stack([np.roll(y,j) for j in range(-2,3)]),axis=0)
 chin=int(round(np.median(np.where(y>=y.max()-1))))
 p=[]
 for mid,side in [(282,-1),(368,1)]:
  if mode!='turn' and motion['blink'][i]>0:
   p.extend(['','']);continue
  a=motion['turn'][i];cx=round(325+3.35*a+side*(42-.035*a*a))
  t=cv.cvtColor(template[261:293,mid-16:mid+16],cv.COLOR_BGR2GRAY)
  corr=cv.matchTemplate(cv.cvtColor(im[236:311,cx-32:cx+32],cv.COLOR_BGR2GRAY),t,cv.TM_CCOEFF_NORMED)
  _,_,_,(dx,dy)=cv.minMaxLoc(corr)
  l,c,r=corr[dy-1:dy+2,dx]
  p.extend([cx-16+dx,round(float(dy+252+.5*(l-r)/(l+r-2*c)),2)])
 prefix='単体' if mode=='turn' else '通し'
 return [*p,*[float(nose[i][prefix+'MP4'+k]) for k in 'XY'],chin,int(y.max())]
live={k:read(k) for k in ['turn','continuity']}
names=['matched','continuity','turn']
with (here/'positions.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['VR版','F','区間秒','通し秒','水平角','閉眼量']+[v+k+axis for v in ['Live2D','VR'] for k in ['左虹彩','右虹彩','鼻','顎'] for axis in 'XY']+['後髪上衣','後髪スカート','前髪上衣','前髪スカート'])
 for j,mode in enumerate(names):
  kind='turn' if mode=='turn' else 'continuity'
  for i,row in enumerate(data[j]):
   im=live[kind][i]
   p=metrics(im,i,live[kind][0],kind)
   w.writerow([mode,i,f'{i/30:.3f}',f'{(398+i)/30:.3f}',*row[1:3],*p,*row[3:]])
navy='#182d48'
colors=['#225478','#00786d','#845435']
fonts={i:ImageFont.truetype('meiryob.ttc',i) for i in (14,16,18,20,23)}
def label(x,y,s,n=18,c=navy,anchor='lm'):d.text((x,y),s,font=fonts[n],fill=c,anchor=anchor)
def X(i):return 75+int(i*12.25)
def Y(v):return 694-round(v*1.01)
def strip(v):return cv.resize(v[100:510,119:529,::-1],(420,420),interpolation=cv.INTER_CUBIC)
for mode in names:
 pipe=output('alpha44-'+mode+'.mp4',600,600)
 for i in range(97):
  im=cv.imread(str(tmp/f'{mode}-{i+1:04}.png'))
  assert im.shape==(600,600,3)
  pipe.stdin.write(im[:,:,::-1].tobytes())
 finish(pipe)
for main in [True,False]:
 w,h=(1296,828) if main else (870,576)
 base=Image.new('RGB',(w,h),'#f2f6fa')
 d=ImageDraw.Draw(base)
 d.rectangle((0,0,w,56),fill=navy)
 label(20,29,'瀬尾 凪    /    顔の左右往復     '+('通し版' if main else '単体版'),23,'white')
 titles=['Live2D   v183','VR   α44    /    鼻の振れ幅を合わせた場合','VR   α44    /    同じ入力値を度数に使用'] if main else ['Live2D   v183','VR   α44    /    同じ入力値を度数に使用']
 for j,t in enumerate(titles):
  x=12+j*426
  d.rectangle((x,68,x+419,108),fill=colors[j]);label(x+210,88,t,18,'white','mm')
 if main:
  label(20,589,'鼻の横移動（px）',18)
  label(1272,589,'正面が 0、画面右が ＋   ｜   Live2D は鼻の線、VR は鼻先の頂点',16,navy,'rm')
  ss=[np.array([float(r['通しMP4X']) for r in nose])-324,data[0,:,7]-324,data[1,:,7]-324]
  for level in [75,0,-75]:
   d.line((X(0),Y(level),X(96),Y(level)),fill='#b0bfcc')
   label(61,Y(level),str(level),14,navy,'rm')
  for i in range(0,97,12):
   d.line((X(i),609,X(i),786),fill='#d7e0e8')
   label(X(i),803,f'{i/30:.1f} s',14,navy,'mm')
  for j in (2,1,0):d.line([(X(i),Y(v)) for i,v in enumerate(ss[j])],fill=colors[j],width=3)
 pipe=output('compare.mp4' if main else 'single.mp4',w,h)
 if main:slow=output('slow.mp4',w,h,'15/2')
 for i in range(97):
  pic=base.copy();d=ImageDraw.Draw(pic)
  label(w-22,29,f'F{i:02}    {i/30:.3f} s'+(f'      /      通し {(398+i)/30:.3f} s' if main else ''),20,'white','rm')
  pic.paste(Image.fromarray(strip(live['continuity' if main else 'turn'][i])),(12,109))
  for j in ([0,1] if main else [2]):
   im=Image.open(tmp/f'{names[j]}-{i+1:04}.png').convert('RGB')
   k=j+1 if main else 1
   vr=im.resize((420,420),Image.Resampling.LANCZOS)
   pic.paste(vr,(12+426*k,109))
   label(222+426*k,551,f'水平角   {data[j,i,1]:+.1f}°',18,colors[k],'mm')
  label(222,551,f'顔向き入力   {motion["turn"][i]:+.1f}',18,colors[0],'mm')
  if main:
   d.line((X(i),606,X(i),784),fill=navy,width=2)
   for j,line in enumerate(ss):
    y=Y(line[i]);d.ellipse((X(i)-5,y-5,X(i)+5,y+5),fill=colors[j],outline='white')
   if i==72:pic.save(here/'comparison.png')
   slow.stdin.write(pic.tobytes())
  pipe.stdin.write(pic.tobytes())
 finish(pipe)
 if main:finish(slow)
for file in here.glob('*.mp4'):
 cap=cv.VideoCapture(str(file))
 assert cap.get(cv.CAP_PROP_FPS)==30
 count=388 if file.name=='slow.mp4' else 97
 assert sum(cap.read()[0] for _ in range(count+1))==count,file
