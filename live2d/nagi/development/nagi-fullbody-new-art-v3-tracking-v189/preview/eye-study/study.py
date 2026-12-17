from pathlib import Path
import re,csv,cv2 as cv,numpy as np,sys
dest=Path(__file__).resolve().parent
out=dest.parent/'turn-audit'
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
raw=np.memmap(Path(sys.argv[1])/'compare/turn-v189.rgb',dtype='uint8',mode='r',shape=(97,960,640,3))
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
target=d[:,0].reshape(len(a),-1)
def matrix(x,k,hard=False):
 return np.eye(len(k))[abs(x[:,None]-k).argmin(axis=1)] if hard else np.array([np.interp(x,k,v) for v in np.eye(len(k))]).T
def fit(x,y,k,hard=False):
 A=matrix(x,k,hard)
 L=np.diff(np.eye(len(k)),n=2,axis=0)
 return np.linalg.solve(A.T@A+.28*L.T@L,A.T@y)
def evaluate(k,hard=False):
 k=np.array(k,float)
 w=fit(x,target,k,hard)
 pred=matrix(yaw,k,hard)@w
 e=[]
 for i in range(len(x)):
  mask=np.arange(len(x))!=i
  f=fit(x[mask],target[mask],k,hard)
  e.append((matrix(x[i:i+1],k,hard)@f)[0]-target[i])
 return w,pred,np.array(e)
cases=[('7',[-16,-12,-8,0,8,12,16]),('9',[-15,-12,-8,-4,0,4,8,12,15]),('11',[-15,-13,-10,-7,-4,0,4,7,10,13,15])]
import json
def save(name,head,items):
 with (dest/name).open('w',encoding='utf-8-sig',newline='') as f:
  writer=csv.writer(f,lineterminator='\n')
  writer.writerow(head)
  for row in items:writer.writerow([round(float(v),4) if isinstance(v,(float,np.floating)) else v for v in row])
fields=[s+t for s in ('画面左','画面右') for t in ('幅','縦開き','上弓高','下弓高')]
save('observed.csv',['F','顔向き入力','原画']+[v+t for v in ('原画','v189単体') for t in fields],[[int(r[0]),r[1],refs[int(r[0])][0]['label'],*d[i].flatten()] for i,r in enumerate(rows)])
stats=[]
for name,ks in cases:
 for hard in [True,False]:
  w,pred,e=evaluate(ks,hard)
  stats.append([name,'交換' if hard else '補間',*abs(e.reshape(-1,2,4)).mean((0,1)),*abs(np.diff(pred,axis=0).reshape(-1,2,4)).max((0,1))[:2]])
stats.append(['v189','単体の実測',*abs(d[:,0]-d[:,1]).mean((0,1)),'',''])
save('results.csv',['段階','方式','幅の平均絶対差','縦開きの平均絶対差','上弓高の平均絶対差','下弓高の平均絶対差','最大幅変化','最大縦開き変化'],stats)
ks=cases[1][1]
w,pred,e=evaluate(ks)
hard=matrix(yaw,np.array(ks),True)@w
save('keys.csv',['顔向き入力',*fields],[[k,*q] for k,q in zip(ks,w)])
save('path.csv',['F','秒','入力','通しの開眼量']+[v+t for v in ('交換','補間') for t in fields],[[i,i/30,yaw[i],motion[i]['開眼入力'],*hard[i],*pred[i]] for i in range(97)])
print('identical keys',abs(np.diff(hard[:,::4],axis=0)).max(),abs(np.diff(pred[:,::4],axis=0)).max())
print('mean vertical',d[:,:,:,1].mean((0,2)))
print('max width jump',np.unravel_index(abs(np.diff(hard[:,::4],axis=0)).argmax(),(96,2)))
for n in [0,12,23,35,56,88,72]:
 i=next(i for i,r in enumerate(rows) if r[0]==n)
 print(n,d[i,:,:,:2].ravel())
from PIL import Image,ImageDraw,ImageFont
font=ImageFont.truetype('meiryob.ttc',17)
sheets=[]
for i,r in enumerate(rows):
 n=int(r[0]);sheet=Image.new('RGB',(1320,118),'#142335')
 draw=ImageDraw.Draw(sheet)
 draw.text((12,24),f'F{n:02}',font=font,fill='#d7e7ff')
 draw.text((12,58),f'{yaw[n]:+.2f}',font=font,fill='#9be5d0')
 for j,im in enumerate([refs[n][0]['im'],cv.resize(raw[n,:384,160:480,::-1],(640,768),interpolation=cv.INTER_LANCZOS4)]):
  sheet.paste(Image.fromarray(cv.resize(im[247:305,180:470],(610,118),interpolation=cv.INTER_CUBIC)[:,:,::-1]),(90+615*j,0))
 sheets.append(sheet)
def gallery(indices,file):
 page=Image.new('RGB',(1320,len(indices)*122+50),'#142335')
 draw=ImageDraw.Draw(page)
 for j,t in enumerate(['F / 入力','原画イラスト','v189　単体・開眼']):draw.text(([8,304,906][j],13),t,font=font,fill='#f3d79a')
 for i,k in enumerate(indices):page.paste(sheets[k],(0,50+122*i))
 page.save(dest/file,quality=96,subsampling=0)
gallery([next(i for i,r in enumerate(rows) if r[0]==f) for f in [23,17,12,41,0,56,83,64,72]],'angles.jpg')
gallery(range(len(rows)),'all.jpg')
cv.imwrite(str(dest/'points.png'),np.vstack(lines))
payload=dict(x=x.tolist(),frames=[int(r[0]) for r in rows],observed=d.round(2).tolist(),ks=ks,keys=w.round(2).tolist(),yaw=yaw.tolist(),hard=hard.round(2).tolist(),smooth=pred.round(2).tolist())
(dest/'index.html').write_text((dest/'template.txt').read_text(encoding='utf-8-sig').replace('STUDY_DATA',json.dumps(payload,separators=(',',':'))),encoding='utf8')
