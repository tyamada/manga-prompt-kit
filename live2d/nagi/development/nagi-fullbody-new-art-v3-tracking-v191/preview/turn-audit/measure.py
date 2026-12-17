from pathlib import Path
import re,sys,csv,cv2 as cv,numpy as np
dest=Path(__file__).resolve().parent
old=dest.parents[2]/'nagi-fullbody-new-art-v3-tracking-v190/preview/turn-audit'
# Use the same image registration and sampling as in the planning study.
out=old
mid=out.parents[2]/'nagi-fullbody-new-art-v3-turn-midpoints-v1'

def original(path):
 a=cv.imread(str(mid/path),-1)
 if a.shape[2]==4:a=((a[:,:,:3].astype(float)*a[:,:,3:]+244.*(255-a[:,:,3:]))/255).astype('uint8')
 h,w=a.shape[:2]
 s=(1920 if 'idle' in path or 'v112' in path else 768)/h
 y=0.
 if 'v85' in path or 'v112' in path:
  b,g,r=a.astype('int16').transpose(2,0,1)
  top=np.where(r<125)[0].min()
  ribbon=np.where((g-r>24)&(b>r))[0].mean()
  s=394/(ribbon-top)
  y=94-top*s
 dx=320-w*s/2
 return cv.warpAffine(a,np.array([[s,0,dx],[0,s,y]]),(640,768),borderValue=(244,244,244)),[dx,y,w*s,h*s]
refs={};ang={}
for l in (mid/'README.md').read_text(encoding='utf8').splitlines():
 if not re.match(r'^\| \d',l):continue
 n=int(l.split('|')[2]);ang[n]=float(l.split('|')[-2]);refs[n]=[]
 for name,path in re.findall(r'\[([^]]+)\]\((.*?)\)',l):
  im,geo=original(path)
  refs[n].append(dict(label=name,file=path,im=im,geo=geo))
def read(file):
 return list(csv.DictReader(file.open(encoding='utf-8-sig')))
motion=read(out/'trajectory.csv')
yaw=np.array([float(row['顔向き入力']) for row in motion])
raw=np.memmap(Path(sys.argv[1])/'compare/turn-v191.rgb',dtype='uint8',mode='r',shape=(97,960,640,3))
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
  fill=np.flatnonzero(mask&(np.arange(len(b))<296)&(np.arange(len(b))>y[j]))
  if len(fill):bottom[j]=fill[-1]
 def levels(arr):
  if side=='右':arr=arr[::-1]
  return [float(np.nanmedian(arr[round(a*len(arr)):round((a+.13)*len(arr))])) for a in (.18,.435,.69)]
 return [l,h,h-l+1,*levels(y),*levels(bottom)]

def overlay(im,points):
 a=im.copy()
 for v in points:
  for x in v[:2]:cv.line(a,(x,258),(x,295),(60,170,5),1)
  for j,t in enumerate([.245,.5,.755]):
   x=round(v[0]+(v[1]-v[0])*t)
   for y,c in [(v[3+j],(0,120,255)),(v[6+j],(215,160,0))]:
    if np.isfinite(y):cv.circle(a,(x,round(y)),1,c,-1)
 return a[247:305,180:470]
rows=[];lines=[];imgs={}
for n in sorted(refs,key=lambda i:yaw[i]):
 if n==96:continue
 im=refs[n][0]['im']
 vid=cv.resize(raw[n,:384,160:480,::-1],(640,768),interpolation=cv.INTER_LANCZOS4)
 measured=[]
 for j,a in enumerate([im,vid]):
  points=[]
  for s in [-1,1]:
   guess=round(325+3.35*yaw[n]+s*(42-.035*yaw[n]**2))
   v=eye(a,guess,'左')
   points.append(v)
  measured.append(points)
  imgs[n,j]=overlay(a,points)
 line=np.hstack([imgs[n,0],imgs[n,1]])
 cv.putText(line,str(n),(1,16),0,.45,(0,0,238),1)
 lines.append(line)
 rows.append([n,yaw[n],*np.array(measured).flatten()])
a=np.array(rows)
x=a[:,1]
z=a[:,2:].reshape(-1,2,2,9)
def dims(z):
 y=z[...,3:9]
 return np.stack([z[...,2],y[...,4]-y[...,1],(y[...,0]+y[...,2])/2-y[...,1],y[...,4]-(y[...,3]+y[...,5])/2],axis=-1)
d=dims(z)
prev=read(old/'eyes.csv')
oldraw=np.memmap(Path(sys.argv[2])/'compare/turn-v190.rgb',dtype='uint8',mode='r',shape=raw.shape)
records=[];sheets=[]
for i,row in enumerate(prev):
 n=int(row['F'])
 assert n==a[i,0]
 before=np.array(list(row.values())[3:11]+list(row.values())[-8:],float).reshape(2,2,4)
 assert np.allclose(before[0],d[i,0])
 records.append([n,round(n/30,3),yaw[n],*before.flatten(),*d[i,1].flatten()])
 cells=[]
 for j,im in enumerate([refs[n][0]['im']]+[cv.resize(seq[n,:384,160:480,::-1],(640,768),interpolation=cv.INTER_LANCZOS4) for seq in (oldraw,raw)]):
  tile=cv.resize(im[244:307,185:465],(560,126),interpolation=cv.INTER_CUBIC)
  tile=cv.copyMakeBorder(tile,32,0,1,1,cv.BORDER_CONSTANT,value=(54,38,27))
  cv.putText(tile,['ART    F%02d    %.3fs'%(n,n/30),'v190','v191'][j],(12,23),0,.62,(230,243,253),1,cv.LINE_AA)
  cells.append(tile)
 sheets.append(np.hstack(cells))
with (dest/'eyes.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['F','秒','顔向き入力']+[v+s+t for v in ['原画','v190','v191'] for s in '左右' for t in ['幅','縦開き','上弓高','下弓高']])
 w.writerows(records)
values=np.array(records)[:,3:].reshape(-1,3,2,4)
print('mae',abs(values[:,1:]-values[:,:1]).mean(axis=(0,2)))
for n in [0,12,23,53,72,94]:
 print(n,values[list(a[:,0]).index(n),:,:,:2].reshape(-1))
cv.imwrite(str(dest/'angles.jpg'),np.vstack([sheets[list(a[:,0]).index(n)] for n in [23,17,12,6,0,56,83,64,72]]))
cv.imwrite(str(dest/'all-eyes.jpg'),np.vstack(sheets))
cv.imwrite(str(dest/'points.png'),np.vstack(lines))
# Cross-check the open frames of the continuous sequence and the protected regions.
seq=[np.memmap(Path(folder)/f'compare/continuity-v{version}.rgb',dtype='uint8',mode='r',shape=(567,960,640,3)) for folder,version in [(sys.argv[2],190),(sys.argv[1],191)]]
iris=read(dest.parent/'iris.csv')[97:]
assert len(iris)==97
for first,last in [(0,398),(498,567)]:
 for frame in range(first,last):
  assert np.array_equal(seq[0][frame],seq[1][frame])
for before,after in [(oldraw,raw),(seq[0][398:495],seq[1][398:495])]:
 for n in range(97):
  assert np.array_equal(before[n,151:215],after[n,151:215]),n
continuous=[]
for i,record in enumerate(records):
 n=record[0]
 if float(iris[n]['開眼量'])!=1:continue
 vals=[]
 for frames in seq:
  frame=cv.resize(frames[n+398,:384,160:480,::-1],(640,768),interpolation=cv.INTER_LANCZOS4)
  pts=np.array([eye(frame,round(325+3.35*yaw[n]+s*(42-.035*yaw[n]**2)),'左') for s in (-1,1)])
  vals.extend(dims(pts).flatten())
 continuous.append([*record[:11],*vals])
with (dest/'open-continuity.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(next(csv.reader((dest/'eyes.csv').open(encoding='utf-8-sig'))))
 w.writerows(continuous)
c=np.array(continuous)[:,3:].reshape(-1,3,2,4)
print('continuous',len(c),abs(c[:,1:]-c[:,:1]).mean(axis=(0,2)))
# Compare at actual drawing times in chronological order, one second each.
import subprocess
from PIL import Image, ImageDraw, ImageFont
font=ImageFont.truetype('meiryob.ttc',24)
small=ImageFont.truetype('meiryo.ttc',19)
movie=dest/'eye-comparison.mp4'
with subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1120x900','-r','1','-i','-','-vf','fps=30','-c:v','libx264','-crf','13','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],stdin=subprocess.PIPE) as proc:
 for i in np.argsort(a[:,0]):
  n=int(a[i,0])
  card=Image.new('RGB',(1120,900),'#172739')
  pen=ImageDraw.Draw(card)
  pen.text((28,20),'瀬尾 凪     顔の左右往復     /     開眼時の比較',font=font,fill='white')
  pen.text((1092,20),f'F{n:02}     {n/30:.3f} 秒     入力 {yaw[n]:+.2f}',font=font,fill='#95e4db',anchor='rt')
  for j,title in enumerate(['原画   '+refs[n][0]['label'],'v190','v191    9段階補間']):
   im=sheets[i][32:,562*j+1:562*j+561]
   tile=cv.resize(im,(1000,224),interpolation=cv.INTER_LANCZOS4)
   y=66+272*j
   card.paste(Image.fromarray(tile[:,:,::-1]),(60,y+36))
   pen.text((60,y),title,font=font,fill='#95e4db' if j==2 else 'white')
   note='    /    '.join(f'{side}   {width:g} × {height:g} px' for side,(width,height) in zip(['左','右'],values[i,j,:,:2]))
   pen.text((1060,y+2),note,font=small,fill='#dce6f3',anchor='rt')
  proc.stdin.write(card.tobytes())
assert proc.returncode==0
cap=cv.VideoCapture(str(movie))
assert sum(cap.read()[0] for _ in range(1021))==1020
cap.release()
