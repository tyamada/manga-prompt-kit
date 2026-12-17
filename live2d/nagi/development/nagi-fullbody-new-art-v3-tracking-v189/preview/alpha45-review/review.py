from pathlib import Path
import cv2 as cv,numpy as np,csv,sys
work=base=Path(sys.argv[1])
tmp=base.parent/'phase-2-5-motion-v186'/'alpha45/follow'
d=np.load(tmp/'screen.npz')
eyes=d['v'][0,d['iris']]
origin=(eyes.min(0)+eyes.max(0))/2
scale=1079.880517814267
def vr(n):
 im=cv.imread(str(tmp/f'matched-{n+1:04}.png'))
 k=scale*.635/1000
 return cv.warpAffine(im,np.array([[k,0,324-300*k],[0,k,277-500*k+(origin[2]-1.374)*scale]]),(640,800),flags=cv.INTER_LANCZOS4,borderValue=(247,238,231))
def live(w,v):
 a=np.memmap(w/f'compare/continuity-v{v}.rgb',mode='r',dtype='uint8',shape=(567,960,640,3))[398:495]
 return lambda n:cv.resize(a[n,:400,160:480,::-1],(640,800),interpolation=cv.INTER_LANCZOS4)
out=Path(__file__).resolve().parent
audit=out.parent/'face-audit'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
face=read(audit/'face.csv')
ear=read(audit/'ears.csv')
new=live(work,189)

def eye(im,x,side):
 b,g,r=im.astype(float).transpose(2,0,1)
 # Upper lash span between obstructions, excluding hair columns.
 first=np.zeros(640,int)
 ok=np.zeros(640,bool)
 c=round(x)
 # Track the first dark stroke across each column with a bounded slope.
 for i in range(c-43,c+44):
  ix=np.where((g[259:291,i]<104)&(g[258:290,i]>=104))[0]+259
  if not len(ix) or g[296,i]<106:continue
  first[i]=ix[0]
  ok[i]=True
 seed=min(np.where(ok)[0],key=lambda i:abs(i-c)+.3*abs(first[i]-269))
 ends=[]
 for step in (-1,1):
  last=seed
  for i in range(seed+step,c+42*step,step):
   if abs(last-i)>3:break
   gap=abs(last-i)
   ix=np.where((g[259:291,i]<104)&(g[258:290,i]>=104))[0]+259
   if not len(ix) or g[296,i]<106:continue
   near=min(ix,key=lambda j:abs(j-first[last]))
   if abs(near-first[last])>2*gap+1:continue
   first[i]=near
   last=i
  ends.append(last)
 l,h=ends
 xs=np.arange(l,h+1)
 y=first[xs].astype(float);y[~ok[xs]]=np.nan
 bottom=np.full(len(xs),np.nan)
 for j,i in enumerate(xs):
  if not ok[i]:continue
  mask=(b[:,i]-r[:,i]>-16)&(b[:,i]-g[:,i]>-9)
  fill=np.flatnonzero(mask&(np.arange(800)<296)&(np.arange(800)>y[j]))
  if len(fill):bottom[j]=fill[-1]
 def levels(arr):
  if side=='右':arr=arr[::-1]
  return [float(np.nanmedian(arr[round(a*len(arr)):round((a+.13)*len(arr))])) for a in (.18,.435,.69)]
 return [l,h,h-l+1,*levels(y),*levels(bottom)]
def center(n,side,kind):
 return float(face[n][kind+side+'虹彩X'] or np.interp(n,[43,52,91,96],[float(face[i][kind+side+'虹彩X']) for i in (43,52,91)]+[float(face[0][kind+side+'虹彩X'])]))
def ticks(im,v,s):
 l,h=v[:2]
 for x in (l,h):cv.line(im,(x,258),(x,296),(100,190,0))
 for i,t in enumerate([.245,.5,.755]):
  x=round(l+(h-l)*(t if s=='左' else 1-t))
  for k,c in [(3,(0,120,255)),(6,(210,170,0))]:
   if np.isfinite(v[i+k]):cv.circle(im,(x,round(v[i+k])),1,c,-1)

def save(name,rows):
 with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
  csv.writer(f,lineterminator='\n').writerows(rows)
def num(x):return '' if not np.isfinite(x) else round(float(x),2)
hair=read(out.parents[2]/'nagi-fullbody-new-art-v3-tracking-v186/preview/alpha45/hair.csv')
measures=[['F','区間秒','通し秒','側','閉眼量','版','左端','右端','幅','上外','上中','上内','下外','下中','下内','上縁の弓高','下縁の弓高','中央の高さ']]
locks=[['F','側','高さ','v189 X','VR X','v189正面比','VR正面比','移動差']]
samples=[];frames=[]
for n in range(97):
 ims=[new(n),vr(n)]
 line=[];closed=float(face[n]['閉眼量'])
 obs=[]
 for kind,im in zip(('Live2D','VR'),ims):
  view=im.copy()
  for side in '左右':
   v=eye(im,center(n,side,kind),side)
   if closed>=.69:v[6:]=[np.nan]*3
   ticks(view,v,side)
   v.extend([(v[3]+v[5])/2-v[4],v[7]-(v[6]+v[8])/2,v[7]-v[4]])
   measures.append([n,face[n]['区間秒'],face[n]['通し秒'],side,closed,kind,*map(num,v)])
   obs.append(v)
  line.append(view[246:306,176:472])
 samples.append(np.array(obs).reshape(2,2,-1))
 for i,row in enumerate(hair[6*n:6*n+6]):
  y=int(row['Y'])
  aim=[246,234,244,403,416,407][i]+float(row['alpha45正面比'])*[.93,.84,.85][i%3]*min(1,n/5,(96-n)/6)
  u=round(aim)
  b,g,r=ims[0][y-1:y+2,u-30:u+31].mean(axis=0).T
  xs=np.where((g<145)&(r>g-25))[0]+u-30
  seg=max(np.split(xs,np.where(np.diff(xs)>1)[0]+1),key=len)
  assert len(seg)>5
  mid=(int(seg[0])+int(seg[-1]))/2
  dx=mid-locks[1+i][3] if n else 0
  target=float(row['alpha45正面比'])
  locks.append([n,row['画面側'],row['高さ'],mid,row['alpha45 X'],dx,target,num(dx-target)])
  for im,x in zip(ims,[mid,float(row['alpha45 X'])]):
   cv.circle(im,(round(x),y),4,(50,245,240),-1,cv.LINE_AA)
 frames.append((ims,line))
save('eyes.csv',measures);save('hair.csv',locks)
v=np.array(samples)

from PIL import Image,ImageDraw,ImageFont
import subprocess
font={i:ImageFont.truetype('meiryob.ttc',i) for i in (15,17,19,22,26)}
def fmt(x):return f'{float(x):+.1f}'
proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1440x744','-r','15/2','-i','-','-vf','fps=30','-pix_fmt','yuv420p','-c:v','libx264','-crf','14','-movflags','+faststart',str(out/'review.mp4')],stdin=subprocess.PIPE)
table=[['F','秒','通し秒','閉眼量','左幅差','右幅差','口X差','口Y差','顎X差','顎Y差','耳側','耳X差','下顎幅差','襟元左移動差','襟元右移動差','胸元左移動差','胸元右移動差','毛先左移動差','毛先右移動差']]
for n,(ims,lines) in enumerate(frames):
 f=face[n];e=ear[n];h=locks[1+n*6:7+n*6]
 a=Image.new('RGB',(1440,744),'#152333');draw=ImageDraw.Draw(a)
 def txt(x,y,t,size=17,color='#e5edf3',anchor='lm'):draw.text((x,y),t,font=font[size],fill=color,anchor=anchor)
 txt(20,31,'Live2D   v189',22,'#83e5d7');txt(394,31,'VR   alpha45',22,'#ffc684')
 txt(782,31,f'F{n:02}    {n/30:.3f} 秒',26);txt(1150,31,f'通し  {(398+n)/30:.3f} 秒   /   30 fps',17)
 for j,(im,line) in enumerate(zip(ims,lines)):
  key=['Live2D','VR'][j];name=['v189','VR'][j]
  x=round(float(e[name+'耳外縁X']))
  cv.line(im,(x-6,277),(x+6,277),(25,105,250),2)
  for label in ['口','顎先']:
   pt=tuple(round(float(f[key+label+k])) for k in 'XY')
   cv.circle(im,pt,5,(105,70,224),1,cv.LINE_AA)
  y=round(277+.76*(float(f[key+'顎先Y'])-277))
  for side in '左右':
   x=round(float(f[key+'輪郭76%'+side+'X']))
   cv.circle(im,(x,y),3,(220,130,10),-1,cv.LINE_AA)
  a.paste(Image.fromarray(im[54:706,138:510,::-1]),(12+j*378,58))
  a.paste(Image.fromarray(cv.resize(line,(640,130),interpolation=cv.INTER_CUBIC)[:,:,::-1]),(782,58+j*136))
 txt(20,727,'黄  横髪の中心　　赤  口・顎先　　青  下顎の幅　　橙  耳の外縁',15)
 txt(784,350,'上段  v189　下段  alpha45　｜　緑  暗線の両端　橙  上縁　水色  下縁',15)
 txt(784,394,'v189 − alpha45    /    px',19,'#87dfd2')
 txt(1415,393,'＋ は右・下・広い方向',15,anchor='rm')
 delta=v[n,0,:,2]-v[n,1,:,2]
 mouth=[f['差口'+k] for k in 'XY'];chin=[f['差顎先'+k] for k in 'XY']
 locksD=[row[-1] for row in h];jaw=f['差輪郭76%幅']
 table.append([n,f['区間秒'],f['通し秒'],f['閉眼量'],*delta,*mouth,*chin,e['測定側'],e['差X'],jaw,*[locksD[i] for i in [0,3,1,4,2,5]]])
 rows=[('まぶたの暗線幅   左 / 右',delta),('口の中心   X / Y',mouth),('顎先   X / Y',chin),('耳の外縁（'+e['測定側']+'）X   /   下顎幅',[e['差X'],jaw])]
 rows.extend([(label+' の移動量   左 / 右',[locksD[i],locksD[i+3]]) for i,label in enumerate(['襟元','胸元','毛先付近'])])
 for i,(label,values) in enumerate(rows):
  y=437+i*42;draw.line((782,y-21,1418,y-21),fill='#34495b')
  txt(787,y,label,17)
  for k,val in enumerate(values):txt(1260+k*149,y,fmt(val),19,'#f3c08c' if abs(float(val))>=5 else '#e4ecf5','rm')
 txt(784,728,'横髪は正面からの水平移動。閉じかけと閉眼時の幅はまぶたの線の長さ。',15)
 proc.stdin.write(a.tobytes())
 if n in [0,24,48,66,72,94]:a.save(out/f'frame-{n:02}.jpg',quality=95,subsampling=0)
 if n%6==0:sheet=Image.new('RGB',(2880,2232),'#152333')
 sheet.paste(a,(1440*(n%2),744*(n%6//2)))
 if n%6==5 or n==96:sheet.save(out/f'sheet-{n//6}.webp',quality=93)
proc.stdin.close();assert proc.wait()==0
save('frames.csv',table)
cap=cv.VideoCapture(str(out/'review.mp4'));assert sum(cap.read()[0] for _ in range(389))==388
