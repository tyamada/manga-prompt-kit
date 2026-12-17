from pathlib import Path
import re,sys,csv,cv2 as cv,numpy as np
dest=Path(__file__).resolve().parent
# Use the same image registration and sampling as in the planning study.
out=dest.parents[2]/'nagi-fullbody-new-art-v3-tracking-v190/preview/turn-audit'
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
 return xs,y,bottom

def decode(file):
 cap=cv.VideoCapture(str(dest.parent/file))
 arr=[cap.read()[1] for _ in range(97)]
 assert all(im is not None for im in arr) and not cap.read()[0]
 cap.release()
 return arr
solo=decode('turn-v191.mp4')
cont=decode('turn-continuity-v191.mp4')
core=[cv.resize(frame[:384,160:480,::-1],(640,768),interpolation=cv.INTER_LANCZOS4) for frame in raw]
spans=np.loadtxt(dest.parent/'span-191.csv',skiprows=1,delimiter=',')[:,3:]
def sample(im,n,side):
 c=round(325+3.35*yaw[n]+(2*side-1)*(42-.035*yaw[n]**2))
 x,y,b=eye(im,c,'左')
 if side==0:x,y,b=x[::-1],y[::-1],b[::-1]
 g=im[:,:,1].astype(float)
 t=np.linspace(0,1,len(x))
 widths=[]
 for i,j in zip(x,y):
  if not np.isfinite(j):widths.append(np.nan);continue
  r=g[int(j):int(j)+14,i]
  loc=np.flatnonzero(r>=104)
  widths.append(float(loc[0]) if len(loc) else np.nan)
 widths=np.array(widths)
 def pick(z,a,k):
  v=z[(t>=a)&(t<=k)&np.isfinite(z)]
  return np.median(v) if len(v) else np.nan
 def tilt(z):
  return np.degrees(np.arctan2(pick(z,.14,.26)-pick(z,.74,.86),.6*(len(x)-1)))
 def arc(z):
  u=np.arange(.1,.91,.1)
  p=np.array([pick(z,a-.065,a+.065) for a in u])
  return np.hypot(np.diff(p),np.diff(u)*(len(x)-1)).sum()
 a=pick(widths,.05,.19);d=pick(widths,.69,.83);e=pick(widths,.94,1)
 return np.array([len(x),arc(y),tilt(y),tilt(b),pick(b,.44,.56)-pick(y,.44,.56),a,d,e,d-e,pick(y,.76,.85)-pick(y,.95,1),x[0],x[-1]]),(x,y,b)
def get(im,n):return np.array([sample(im,n,k)[0] for k in (0,1)])
vid=np.array([get(im,n) for n,im in enumerate(solo)])
base=np.array([get(im,n) for n,im in enumerate(core)])
arts={n:[get(r['im'],n) for r in rr] for n,rr in refs.items()}
keys=sorted(refs)
ref=np.array([arts[n][0] for n in keys])
target=np.array([[np.interp(np.arange(97),keys,v) for v in side] for side in ref.transpose(1,2,0)]).transpose(2,0,1)

import json,subprocess
from PIL import Image,ImageFont,ImageDraw
def write(name,header,rows):
 with (dest/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(header)
  for row in rows:w.writerow([round(float(x),3) if isinstance(x,(np.floating,float)) and np.isfinite(x) else '' if isinstance(x,(np.floating,float)) else x for x in row])
cols=['上横幅','上中央80%弧長','上角度','下境界角度','縦開き','内側暗線厚','外側暗線厚','末端暗線厚','外側から末端の細り','末端上昇','目頭X','目尻X']
data=[];pairs=[];frames=[];gallery=[]
def crop(im):
 return im[245:309,184:472]
def marked(im,n):
 a=im.copy()
 for s in (0,1):
  x,y,b=sample(im,n,s)[1]
  for i in (x[0],x[-1]):
   cv.line(a,(i,254),(i,258),(0,255,180),1)
   cv.line(a,(i,293),(i,297),(0,255,180),1)
  for z,col in [(y,(0,135,255)),(b,(239,178,0))]:
   for u in (.2,.8):
    j=round((len(x)-1)*u)
    if np.isfinite(z[j]):cv.circle(a,(x[j],round(z[j])),1,col,-1)
 return crop(a)
def pack(im,n):return np.hstack([crop(im),marked(im,n)])
def push(im):
 gallery.append(im);return len(gallery)-1
artids={n:[push(pack(r['im'],n)) for r in rr] for n,rr in refs.items()}
def brackets(n):
 return [n] if n in refs else [max(j for j in keys if j<n),min(j for j in keys if j>n)]
for n in range(97):
 picks=brackets(n)
 options=[]
 for j in picks:
  for k,r in enumerate(refs[j]):
   options.append([j,r['label'],artids[j][k],arts[j][k].tolist()])
   for s in (0,1):
    pairs.append([n,n/30,j,r['label'],'左右'[s],*arts[j][k][s],*vid[n,s],*(vid[n,s]-arts[j][k][s])])
 for s in (0,1):
  frames.append([n,n/30,398+n,'左右'[s],'/'.join(map(str,picks)),float(motion[n]['開眼入力']),*vid[n,s],*target[n,s],*(vid[n,s]-target[n,s]),base[n,s,0],spans[n,s],*( [vid[n,s,0]-vid[n-1,s,0],target[n,s,0]-target[n-1,s,0],spans[n,s]-spans[n-1,s]] if n else ['']*3 )])
 data.append(dict(art=options,im=push(pack(solo[n],n)),cont=push(np.tile(crop(cont[n]),(1,2,1))),o=float(motion[n]['開眼入力']),v=vid[n].tolist(),w=spans[n].tolist(),t=target[n].tolist()))
assert len(pairs)==334
write('frames.csv',['F','秒','通しF','画面','参照F','通し開眼量']+[tag+c for tag in ['動画','原画または補間','差'] for c in cols]+['圧縮前幅','メッシュ幅','動画幅変化','原画補間幅変化','メッシュ幅変化'],frames)
write('pairs.csv',['F','秒','原画F','原画名','画面']+[tag+c for tag in ['原画','動画','差'] for c in cols],pairs)
assert cv.imwrite(str(dest/'eyes.webp'),np.vstack(gallery),[cv.IMWRITE_WEBP_QUALITY,101])
doc=(dest/'template.txt').read_text(encoding='utf8')
(dest/'index.html').write_text(doc.replace('FRAME_DATA',json.dumps(data,ensure_ascii=False,allow_nan=False)),encoding='utf8')
font=ImageFont.truetype('meiryob.ttc',22);small=ImageFont.truetype('meiryo.ttc',18)
def board(n):
 card=Image.new('RGB',(1040,910),'#182335')
 pen=ImageDraw.Draw(card)
 pen.text((40,18),f'瀬尾 凪     /     v191   目の線画                   F{n:02}     {n/30:.3f} 秒',fill='white',font=font)
 ids=brackets(n)
 def orig(j):
  return (f'原画    F{j:02}    {refs[j][0]["label"]}',refs[j][0]['im'],arts[j][0])
 panels=[orig(ids[0]),('v191    単体',solo[n],vid[n]),orig(ids[-1]) if len(ids)>1 else ('v191    通し    開眼量 %.2f'%data[n]['o'],cont[n],None)]
 for k,(label,im,d) in enumerate(panels):
  y=65+278*k
  pen.text((44,y),label,font=font,fill='#80edcf' if k==1 else 'white')
  if d is not None:
   pen.text((996,y+4),'   ／   '.join(f'{s}   幅 {r[0]:.0f} px   傾き {r[2]:+.1f}°' for s,r in zip('左右',d)),fill='#c4d5eb',font=small,anchor='rt')
  card.paste(Image.fromarray(cv.resize(crop(im),(954,212),interpolation=cv.INTER_CUBIC)[:,:,::-1]),(43,y+41))
 return card
with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-s','1040x910','-pix_fmt','rgb24','-r','5','-i','-','-vf','fps=30','-c:v','libx264','-crf','13','-pix_fmt','yuv420p','-movflags','+faststart',str(dest/'review.mp4')],stdin=subprocess.PIPE) as p:
 for n in range(97):p.stdin.write(board(n).tobytes())
assert p.returncode==0
cap=cv.VideoCapture(str(dest/'review.mp4'))
assert sum(cap.read()[0] for _ in range(583))==582
cap.release()
def strip(nums,art):
 panels=[]
 for n in nums:
  ims=[refs[n][0]['im'],solo[n]] if art else [solo[n-1],solo[n]]
  row=Image.new('RGB',(1440,203),'#19273b')
  d=ImageDraw.Draw(row)
  for i,im in enumerate(ims):
   j=n if art or i else n-1
   d.text((12+i*720,5),('原画' if art and not i else 'v191')+f'    F{j:02}   {j/30:.3f} 秒',font=font,fill='#d6eee7')
   row.paste(Image.fromarray(cv.resize(crop(im),(720,160),interpolation=cv.INTER_CUBIC)[:,:,::-1]),(720*i,39))
  panels.append(np.asarray(row))
 return np.vstack(panels)
Image.fromarray(strip([0,12,23,44,67,70,72,80,94],True)).save(dest/'details.jpg',quality=96,subsampling=0)
Image.fromarray(strip([32,34,67,76,78,80,95],False)).save(dest/'steps.jpg',quality=96,subsampling=0)
