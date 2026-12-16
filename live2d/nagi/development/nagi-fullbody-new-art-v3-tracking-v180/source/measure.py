from pathlib import Path
import sys,cv2 as cv,numpy as np,csv,json,re
out=Path(__file__).resolve().parents[1]/'preview'
mid=out.parents[1]/'nagi-fullbody-new-art-v3-turn-midpoints-v1'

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
motion=json.loads((out.parent/'runtime/motions/ContinuityCheck.motion3.json').read_text(encoding='utf8'))
def values(name):
 s=next(c['Segments'] for c in motion['Curves'] if c['Id']==name)
 return ([s[1]]+s[4::3])[398:495]
angles=values('ParamAngleX')
eyes=values('ParamEyeLOpen')
assert eyes==values('ParamEyeROpen')
assert len(angles)==97
def gray(a):return cv.cvtColor(a,cv.COLOR_BGR2GRAY)
def measure(im,n,label=''):
 a=angles[n];g=gray(im);res=[]
 for side in [-1,1]:
  cx=round(325+3.35*a+side*(42-.035*a*a))
  start=cx-27
  t=gray(frames[0])[265:289,(282 if side<0 else 368)-13:(282 if side<0 else 368)+13]
  score=cv.matchTemplate(g[257:304,start:cx+27],t,cv.TM_CCOEFF_NORMED)
  _,conf,_,(x,y)=cv.minMaxLoc(score)
  res.extend([start+x+13,257+y+12])
 # The full-body F64 alternative shows a much deeper turn. Use visually
 # checked pupil and lip centres for this reference outside the search window.
 if n==64 and '112' in label:
  res=[357,284,416,284,396,345]
 else:
  cx=round(325+3.55*a) if not label else round((res[0]+res[2])/2)
  roi=g[330:350 if '112' in label else 344,cx-18:cx+19].astype(float)
  ridge=cv.GaussianBlur(roi,(9,9),2)-roi
  ridge[roi<70]=0
  strengths=np.clip(ridge-4,0,28)
  ly=int(strengths.sum(1).argmax())
  patch=strengths[max(0,ly-2):ly+3].max(0)
  hits=np.flatnonzero(patch>=max(3,patch.max()*.18))
  if not label and (len(hits)<2 or hits[-1]-hits[0]<12):
   # Ignore one-sided detections of the two faint lip strokes.
   res.extend([np.nan,np.nan])
  else:
   res.extend([cx-18+(hits[0]+hits[-1])/2,330+ly])
 m=g<157
 res.extend([round(np.median(np.argmax(m[188:241],axis=1))),round(np.median(639-np.argmax(m[188:241,::-1],axis=1)))])
 return [float(x) for x in res]
def save(file,header,rows):
 with (out/file).open('w',encoding='utf-8-sig',newline='') as f:
  writer=csv.writer(f,lineterminator='\n')
  writer.writerow(header);writer.writerows([['' if str(x)=='nan' else x for x in row] for row in rows])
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
def draw_edge(im,y,color):
 for x in range(188,452):
  if y[x]>=324 and abs(y[x]-y[x+1])<6:cv.line(im,(x,y[x]),(x+1,y[x+1]),color,1,cv.LINE_AA)
def render(path,count):
 raw=np.memmap(path,dtype='uint8',mode='r',shape=(count,960,640,3))
 return [cv.resize(im[:384,160:480,::-1],(640,768),interpolation=cv.INTER_LANCZOS4) for im in (raw[398:495] if count==567 else raw)]
base,work=map(Path,sys.argv[1:])
first=render(base/'compare/continuity-v179.rgb',567)
last=render(work/'compare/continuity-v180.rgb',567)
frames=first
keys=[50,53,56,59,94]
def metrics(a,n,label=''):
 xy=measure(a,n,label)
 edge=outline(a)[0]
 return np.array([*edge[[0,1,4,5,6,7]],*xy[::2][:3]])
def card(im,label):
 p=cv.copyMakeBorder(im[215:395,180:470],28,0,0,0,cv.BORDER_CONSTANT,value=(70,50,29))
 return cv.putText(p,label,(8,20),0,.5,(255,255,255),1,cv.LINE_AA)
def board(group,filename):
 cv.imwrite(str(out/filename),np.vstack(group))
names=['顎X','顎Y','左頬330','右頬330','左頬345','右頬345','左瞳','右瞳','口']
errors=[]
for kind,a,b in [('通し',first,last),('単体',render(work/'compare/turn-v179.rgb',97),render(work/'compare/turn-v180.rgb',97))]:
 cards=[]
 for n in keys:
  ref=refs[n][0]
  art=ref['im']
  target=metrics(art,n,ref['label'])
  values=[metrics(x[n],n)-target for x in [a,b]]
  if kind=='通し' and eyes[n]<1:
   for val in values:val[6:8]=np.nan
  errors.append([kind,n,f'{n/30:.3f}',f'{(398+n)/30:.3f}',*values[0],*values[1]])
  print(kind,n,*[' '.join(str(round(x,1)) for x in v) for v in values],sep=' | ')
  pics=[]
  for im,label in [(art,'Art'),(a[n],'v179'),(b[n],'v180')]:
   pic=im.copy()
   if label!='Art':
    draw_edge(pic,outline(art)[1],(30,131,255))
    draw_edge(pic,outline(im)[1],(252,180,0))
   pics.append(card(pic,f'{label}  F{n}   {n/30:.3f}s'))
  cards.append(np.hstack(pics))
 board(cards,'outline-'+('solo' if kind=='単体' else 'continuity')+'.png')
save('art.csv',['動画','F','区間秒','通し秒']+[v+x for v in ['v179','v180'] for x in names],errors)
rows=[]
for n in range(97):
 row=[n,f'{n/30:.3f}',f'{(n+398)/30:.3f}']
 for a in [first,last]:
  x,y=outline(a[n])[0][:2]
  step=x-outline(a[n-1])[0][0] if n else 0
  sharp=lambda patch:round(cv.Laplacian(gray(patch),cv.CV_64F).var(),1)
  row.extend([x,y,step,sharp(a[n][310:390,238:414]),sharp(a[n][108:230,194:450])])
 rows.append(row)
save('motion.csv',['F','秒','通し秒']+[v+x for v in ['v179','v180'] for x in ['顎X','顎Y','移動X','顎鮮鋭度','前髪鮮鋭度']],rows)
for n in [*range(59,69),*range(78,88),*range(90,97)]:print(n,*rows[n][3:6],*rows[n][8:11])
for label,idx in [('blink',[48,49,50]),('return',[83,84,85]),('speed',[61,62,63,64,65,66,79,80,81,82,83,84])]:
 board([np.hstack([card(a[n],f'{v}   F{n}') for n in idx[i:i+3]]) for v,a in [('v179',first),('v180',last)] for i in range(0,len(idx),3)],label+'.png')
