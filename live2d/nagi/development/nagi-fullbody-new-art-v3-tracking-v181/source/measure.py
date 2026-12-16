from pathlib import Path
import csv,sys,numpy as np,cv2 as cv
def outline(im):
 b,g,r=im.astype('int16').transpose(2,0,1)
 mask=((g>193)&(r-g>13)&(r>225)&(b<231)).astype('uint8')
 mask[:296]=0;mask[387:]=0
 mask=cv.morphologyEx(mask,cv.MORPH_OPEN,np.ones((5,5),np.uint8))
 count,lab,stats,centres=cv.connectedComponentsWithStats(mask)
 j=1+np.argmax([np.sum(lab[308:335,245:410]==k) for k in range(1,count)])
 m=lab==j
 y=767-np.argmax(m[::-1],axis=0)
 y[~m.any(0)]=0
 y=np.median(np.stack([np.roll(y,j) for j in range(-2,3)]),axis=0).astype(int)
 chin=int(round(np.median(np.where(y>=y.max()-1))))
 edges=[]
 for h in (315,330,345):
  xs=np.where(m[h-1:h+2].sum(0)>=2)[0]
  edges.extend([int(xs.min()),int(xs.max())])
 return np.array([chin,int(y.max()),*edges]),y
out=Path(__file__).resolve().parents[1]/'preview'
base,work=map(Path,sys.argv[1:])
def load(folder,version):
 raw=np.memmap(folder/f'compare/continuity-v{version}.rgb',dtype='uint8',mode='r',shape=(567,960,640,3))
 return [cv.resize(im[:384,160:480,::-1],(640,768),interpolation=cv.INTER_LANCZOS4) for im in raw[398:495]]
def measure(im):
 xy,y=outline(im)
 g=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
 def sharp(s):return round(cv.Laplacian(s,cv.CV_64F).var(),1)
 return [xy[0],xy[1],xy[5],xy[7],int(np.median([np.flatnonzero(y>=h)[-1] for h in range(324,351)])),sharp(g[310:390,238:414]),sharp(np.hstack((g[255:321,211:260],g[255:321,390:435])))]
def decode(path,full=False):
 cap=cv.VideoCapture(str(path))
 assert cap.get(cv.CAP_PROP_FPS)==30
 frames=[]
 for i in range(567 if full else 97):
  ok,im=cap.read()
  assert ok
  if full:
   if 398<=i<495:frames.append(cv.resize(im[:384,160:480],(640,768),interpolation=cv.INTER_LANCZOS4))
  else:frames.append(im)
 assert not cap.read()[0] and len(frames)==97
 return frames
a,b=load(base,180),load(work,181)
def tile(im,text):
 pic=im[230:400,190:450].copy()
 pic=cv.copyMakeBorder(pic,28,0,0,0,cv.BORDER_CONSTANT,value=(68,50,29))
 return cv.putText(pic,text,(7,19),0,.51,(255,255,255),1,cv.LINE_AA)
def sheet(name,groups):
 cells=[]
 for indices in groups:
  for version,images in [(180,a),(181,b)]:
   cells.append(np.hstack([tile(images[n],f'v{version}  F{n}   {n/30:.3f}s') for n in indices]))
 cv.imwrite(str(out/(name+'.png')),np.vstack(cells))
sheet('cheek',[range(63,68)])
sheet('endpoints',[range(0,5),range(92,97)])
rows=[]
basepath=out.parents[1]/'nagi-fullbody-new-art-v3-tracking-v180/preview'
for mode,old,new in [
 ('Core',a,b),
 ('全編',decode(basepath/'continuity-v180-ritsu.mp4',True),decode(out/'continuity-v181-ritsu.mp4',True)),
 ('単体',decode(basepath/'turn-v180.mp4'),decode(out/'turn-v181.mp4')),
 ('区間',decode(basepath/'turn-continuity-v180.mp4'),decode(out/'turn-continuity-v181.mp4'))]:
 series=[]
 for n in range(97):
  x,y=measure(old[n]),measure(new[n])
  rows.append([mode,n,f'{n/30:.3f}',f'{(398+n)/30:.3f}',*x,*y])
  series.append(y)
 print(mode,'chin,cheek',[(int(v[0]),int(v[4])) for v in series[63:68]])
 if mode=='Core':
  for n in [*range(6),*range(63,68),*range(91,97)]:print(n,*rows[n][4:])
with (out/'contours.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['対象','区間F','区間秒','通し秒']+[str(v)+k for v in [180,181] for k in ['顎X','顎Y','右頬330','右頬345','右頬中央値','顎鮮鋭度','耳鮮鋭度']])
 w.writerows(rows)
# Check the jaw tip and ear interiors separately from the surrounding hair.
raws=[np.memmap(folder/f'compare/continuity-v{v}.rgb',dtype='uint8',mode='r',shape=(567,960,640,3))[398:495] for folder,v in [(base,180),(work,181)]]
regions=[np.s_[175:191,302:349],np.s_[132:154,268:276],np.s_[132:154,371:379]]
with (out/'edges.csv').open('w',encoding='utf-8-sig',newline='') as fp:
 w=csv.writer(fp,lineterminator='\n')
 w.writerow(['版','前F','後F','顎前コマ差','左耳前コマ差','右耳前コマ差','顎鮮鋭度','左耳鮮鋭度','右耳鮮鋭度'])
 for ver,raw in zip((180,181),raws):
  for n in [*range(6),*range(91,97)]:
   lap=cv.Laplacian(cv.cvtColor(raw[n],cv.COLOR_RGB2GRAY),cv.CV_64F)
   diff=cv.absdiff(raw[n],raw[max(n-1,0)])
   record=[ver,max(0,n-1),n,*[round(float(diff[s].mean()),2) for s in regions],*[round(float(lap[s].var()),1) for s in regions]]
   w.writerow(record)
   if n in (1,96):print(record)
for data in ['Core','全編','単体','区間']:
 sample=np.array([row[4:] for row in rows if row[0]==data])
 assert np.all(np.diff(sample[63:68,11])>=0)
 if data in ('Core','全編'):assert np.array_equal(sample[63:68,:2],sample[63:68,7:9])
