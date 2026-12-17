from pathlib import Path
import sys,cv2 as cv,numpy as np,csv,json,re
out=Path(__file__).resolve().parent
mid=out.parents[2]/'nagi-fullbody-new-art-v3-turn-midpoints-v1'
clip=out.parent/'continuity-v192-ritsu.mp4'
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
cap=cv.VideoCapture(str(out.parent/'turn-v192.mp4'))
frames=[cap.read()[1] for _ in range(97)]
assert all(im.shape==(768,640,3) for im in frames) and not cap.read()[0]
cap.release()
keys=sorted(refs)
def mask(im):
 b,g,r=im.astype(np.int16).transpose(2,0,1)
 return (g<150)&(r>g-22)&(b-r>6)&(b-g>9)
def bands(row,off=0,limit=2):
 x=np.where(row)[0]+off
 return [(int(a[0]),int(a[-1])) for a in np.split(x,np.where(np.diff(x)>1)[0]+1) if len(a)>=limit]

motion=list(csv.DictReader((out.parents[2]/'nagi-fullbody-new-art-v3-tracking-v191/preview/turn-audit/trajectory.csv').open(encoding='utf-8-sig')))
yaw=np.array([float(r['顔向き入力']) for r in motion])
def features(im,n,cut=False):
 m=mask(im)
 a=round(322+4.06*yaw[n])
 y,x=np.where(m[80:222,140:501]);top=int(y.min()+80)
 def lr(j):
  z=np.flatnonzero(m[j,130:515])+130
  return z[0],z[-1]
 edge=np.array([lr(j) for j in range(160,446)])
 def pair(j):return np.median(edge[j-162:j-157],axis=0).tolist()
 # Trace the main fringe from the forehead, excluding the lashes.
 def bar(y):
  segs=bands(m[y,a-41:a+42],a-41,2)
  return [(l,h) for l,h in segs if l>a-40 and h<a+40]
 sel=bar(247)
 if not sel:sel=bar(253)
 l,h=max(sel,key=lambda z:z[1]-z[0]-.62*abs((z[0]+z[1])/2-a)) if sel else (a-6,a+6)
 mid=(l+h)/2;bw=h-l+1
 yy=247
 for j in range(248,295):
  near=[(p,q) for p,q in bar(j) if q>=l-1 and p<=h+1 and q-p<=h-l+6]
  if not near:
   if j-yy<=2:continue
   break
  l,h=min(near,key=lambda z:abs(sum(z)-l-h))
  yy=j
 tip=(l+h)/2
 def cheek(y):
  return [np.where(m[y,135:a-18])[0][-1]+135,np.where(m[y,a+18:505])[0][0]+a+18]
 cheeks=np.array([np.median([cheek(i) for i in range(y-2,y+3)],axis=0) for y in (303,319)]).flatten()
 locks=[];points=[]
 for k in (0,1):
  prev=[246,404][k];run=[]
  for y in range(456,673):
   b,e=[(188,314),(334,458)][k]
   segs=[(l,r) for l,r in bands(m[y,b:e],b,2) if r-l<53]
   if not segs or (cut and y>642):break
   l,r=max(segs,key=lambda s:s[1]-s[0]-abs(sum(s)/2-prev)*( .25 if y==456 else 2))
   if y!=456 and abs((l+r)/2-prev)>9:break
   prev=(l+r)/2
   run.append((prev,r-l+1,y))
  points.append(run)
  for y in (460,501,570,640):
   v=[r[:2] for r in run if abs(r[2]-y)<=1]
   locks.extend(np.median(v,axis=0) if v else [np.nan,np.nan])
  locks.extend([run[-1][0],run[-1][2]] if run and run[-1][2]>=640 and not cut else [np.nan,np.nan])
 vals=[top,*pair(180),*pair(245),*pair(305),*pair(351),*pair(425),mid,bw,tip,yy,*cheeks,*locks]
 # rear outline, widest bulge, inward corner, crown and exposed rear by the sleeves
 vals.extend(pair(390))
 vals.extend(np.max(abs(edge[205:256]-edge[195:246]),axis=0))
 crown=m[80:190,244:397]
 vals.extend([np.median(np.argmax(crown[:,k:k+7],axis=0))+80 for k in [0,73,146]])
 for y in (622,709):
  a0=m[y-2:y+3]
  vals.extend([np.median(np.argmax(a0[:,:170],axis=1)),639-np.median(np.argmax(a0[:,470:][:,::-1],axis=1))] if not cut or y==622 else [np.nan,np.nan])
 return np.array(vals,float),points,edge,m
labels=['頭頂Y']+[f'{z}{s}X' for z in ('頭上部','こめかみ','耳高さ外縁','後髪上','後髪肩') for s in '左右']+['前髪中央X','前髪幅','前髪先X','前髪先Y']+[f'{y}{s}X' for y in ('頬上','頬下') for s in '左右']+[s+z for s in '左右' for z in ['襟X','襟幅','リボンX','リボン幅','胸X','胸幅','毛先近傍X','毛先近傍幅','長い毛先X','長い毛先Y']]
labels+=['後髪接続左X','後髪接続右X','後髪左段差','後髪右段差','頭頂左Y','頭頂中Y','頭頂右Y','袖外左上X','袖外右上X','袖外左下X','袖外右下X']
v=[features(im,n) for n,im in enumerate(frames)]
art={n:[features(r['im'],n,'v85' in r['file']) for r in rr] for n,rr in refs.items()}
V=np.array([r[0] for r in v])
A=np.array([art[n][0][0] for n in keys])
T=np.array([np.interp(np.arange(97),keys,col) for col in A.T]).T

def write(name,header,rows):
 with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(header)
  for row in rows:w.writerow([round(float(x),3) if isinstance(x,(float,np.floating)) and np.isfinite(x) else '' if isinstance(x,(float,np.floating)) else x for x in row])
def brackets(n):return [n] if n in keys else [max(i for i in keys if i<n),min(i for i in keys if i>n)]
def num(a):return [round(float(z),2) if np.isfinite(z) else None for z in a]
def shape(t):
 m=t[3].astype('uint8')
 m=cv.morphologyEx(m,cv.MORPH_OPEN,np.ones((3,3),np.uint8),anchor=(1,1))
 return cv.morphologyEx(m,cv.MORPH_GRADIENT,np.ones((3,3),np.uint8))
def contour(t):
 c=shape(t)
 return c,cv.distanceTransform(1-c,cv.DIST_L2,5)
regions={'頭頂':(168,80,480,181),'前髪':(228,181,412,264),'耳頬左':(146,275,306,352),'耳頬右':(336,275,500,352),'後髪左':(135,352,211,430),'後髪右':(421,352,507,430),'横髪左':(193,458,305,610),'横髪右':(344,458,451,610),'毛先左':(220,610,298,670),'毛先右':(351,610,426,670)}
def distance(a,b,cut):
 vals=[]
 for x,y,r,h in regions.values():
  if cut:h=min(h,639)
  k=np.s_[y:h,x:r]
  ab=a[1][k][b[0][k]>0];ba=b[1][k][a[0][k]>0]
  vals.append((ab.mean()+ba.mean())/2 if len(ab)*len(ba)>0 else np.nan)
 return vals
def export():
 rid={};pics=[];contours=[];pool={}
 def add(im,t):
  pics.append(im[64:744,64:576])
  contours.append(shape(t)[64:744,64:576]*255)
  return len(pics)-1
 for n in keys:
  for i,r in enumerate(refs[n]):
   rid[n,i]=add(r['im'],art[n][i]);pool[n,i]=contour(art[n][i])
 pairs=[];rows=[];report=[]
 for n in range(97):
  options=[];path=brackets(n);cur=contour(v[n])
  for j in path:
   for k,r in enumerate(refs[j]):
    x=art[j][k][0];d=distance(cur,pool[j,k],'v85' in r['file'])
    pairs.append([n,n/30,j,r['label'],*d,*x,*(V[n]-x)])
    options.append([j,r['label'],rid[j,k],num(x),num(d)])
  dv=V[n]-V[n-1] if n else V[n]*np.nan
  rows.append([n,n/30,398+n,'/'.join(map(str,path)),yaw[n],*V[n],*T[n],*(V[n]-T[n]),*dv])
  report.append(dict(id=add(frames[n],v[n]),a=options,x=num(V[n]),p=num(dv)))
 assert len(pairs)==167 and len(pics)==134
 write('pairs.csv',['F','秒','原画F','原画',*['輪郭距離'+x for x in regions],*['原画'+x for x in labels],*['動画差'+x for x in labels]],pairs)
 write('frames.csv',['F','秒','通しF','参照F','顔向き入力']+[tag+x for tag in ['単体','原画または補間','差','前コマ比'] for x in labels],rows)
 write('summary.csv',['項目','原画時刻数','平均絶対差','差最大F','最大時の符号付き差','動画変化最大F','前コマ比'],summary())
 for i in range(0,len(pics),20):
  for stack,ext in [(pics,'jpg'),(contours,'png')]:
   part=stack[i:i+20]
   while len(part)%4:part.append(np.zeros_like(part[0]))
   sheet=np.vstack([np.hstack(part[t:t+4]) for t in range(0,len(part),4)])
   assert cv.imwrite(str(out/f'sheet-{i//20}.{ext}'),sheet,[cv.IMWRITE_JPEG_QUALITY,96] if ext=='jpg' else [cv.IMWRITE_PNG_COMPRESSION,8])
 (out/'index.html').write_text((out/'template.txt').read_text(encoding='utf8').replace('DATA_HERE',json.dumps([labels,report],ensure_ascii=False,allow_nan=False)),encoding='utf8')
def summary():
 for j,name in enumerate(labels):
  d=V[keys[:-1],j]-A[:-1,j]
  p=np.nanargmax(abs(d));q=np.nanargmax(abs(np.diff(V[:,j])))+1
  yield [name,np.isfinite(d).sum(),np.nanmean(abs(d)),keys[p],d[p],q,V[q,j]-V[q-1,j]]

if __name__=='__main__':export()
