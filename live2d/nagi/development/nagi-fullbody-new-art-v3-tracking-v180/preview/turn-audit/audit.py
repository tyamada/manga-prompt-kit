from pathlib import Path
import sys,cv2 as cv,numpy as np,csv,json,re
out=Path(__file__).resolve().parent
mid=out.parents[2]/'nagi-fullbody-new-art-v3-turn-midpoints-v1'
clip=out.parent/'continuity-v180-ritsu.mp4'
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
cap=cv.VideoCapture(str(clip))
assert cap.get(cv.CAP_PROP_FPS)==30
frames=[];quality=[]
for i in range(495):
 ok,im=cap.read()
 assert ok
 if i<398:continue
 # Use the full-body view for the common canvas. Check the independent close-up too.
 a=cv.resize(im[:384,160:480],(640,768),interpolation=cv.INTER_LANCZOS4)
 b=cv.resize(im[72:872,640:],(576,480),interpolation=cv.INTER_AREA)
 diff=cv.absdiff(a[32:512,32:608],b)
 hair=cv.cvtColor(b[76:198,162:418],cv.COLOR_BGR2GRAY)
 jaw=cv.cvtColor(b[278:358,206:382],cv.COLOR_BGR2GRAY)
 quality.append([round(float(diff.mean()),2),*[round(float(cv.Laplacian(x,cv.CV_64F).var()),1) for x in [hair,jaw]]])
 frames.append(a)
assert len(frames)==97 and len(refs)==35
motion=json.loads((out.parents[1]/'runtime/motions/ContinuityCheck.motion3.json').read_text(encoding='utf8'))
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
pos=np.array([measure(im,n) for n,im in enumerate(frames)])
pos[np.array(eyes)<1,:4]=np.nan
for n,rr in refs.items():
 for r in rr:r['xy']=measure(r['im'],n,r['label'])
names=['左瞳X','左瞳Y','右瞳X','右瞳Y','口X','口Y','髪の左端X','髪の右端X']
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
cn=['顎先X','顎先Y','左頬315','右頬315','左頬330','右頬330','左頬345','右頬345']
contours=[outline(im) for im in frames]
for n,rr in refs.items():
 for r in rr:r['contour']=outline(r['im'])
def draw_edge(im,y,color):
 for x in range(188,452):
  if y[x]>=324 and abs(y[x]-y[x+1])<6:cv.line(im,(x,y[x]),(x+1,y[x+1]),color,1,cv.LINE_AA)
def edgecard(n,r):
 im=frames[n].copy()
 for y,c in [(r['contour'][1],(30,131,255)),(contours[n][1],(252,180,0))]:draw_edge(im,y,c)
 pic=cv.resize(im[279:393,196:452],(448,200),interpolation=cv.INTER_CUBIC)
 pic=cv.copyMakeBorder(pic,27,0,0,0,cv.BORDER_CONSTANT,value=(70,50,29))
 return cv.putText(pic,f'F{n}   {(398+n)/30:.3f}s   Art F{r["n"]}',(8,19),0,.54,(250,250,250),1,cv.LINE_AA)
chinrows=[];chinrefs=[];gallery=[]
for n,(xy,y) in enumerate(contours):
 lo=max(i for i in refs if i<=n);hi=min(i for i in refs if i>=n)
 near=lo if n-lo<=hi-n else hi
 meta=[n,f'{n/30:.3f}',398+n,f'{(398+n)/30:.3f}']
 ref=refs[near][0]
 chinrows.append([*meta,*xy,*(xy-contours[n-1][0] if n else ['']*8),near,*(xy-ref['contour'][0])])
 for i in sorted({lo,hi}):
  for r in refs[i]:
   r['n']=i
   v=xy-r['contour'][0]
   chinrefs.append([*meta,i,r['label'],*v])
   if i==n:gallery.append(edgecard(n,r))
save('contours.csv',['F','秒','通しF','通し秒',*cn,*[k+'前コマ差' for k in cn],'最寄原画F',*[k+'差' for k in cn]],chinrows)
save('contour-pairs.csv',['F','秒','通しF','通し秒','原画F','原画',*[k+'差' for k in cn]],chinrefs)
for j in range(0,len(gallery),15):
 pics=gallery[j:j+15]
 while len(pics)%3:pics.append(np.zeros_like(pics[0]))
 cv.imwrite(str(out/f'contour-{j//15+1}.jpg'),np.vstack([np.hstack(pics[l:l+3]) for l in range(0,len(pics),3)]),[cv.IMWRITE_JPEG_QUALITY,96])
data=[];pairs=[];trajectory=[]
files={'video':'frames.webp'}
for n,xy in enumerate(pos):
 lo=max(i for i in refs if i<=n);hi=min(i for i in refs if i>=n)
 mode='同時刻' if lo==hi else '前後参照'
 rr=[]
 for i in sorted({lo,hi}):
  for r in refs[i]:
   val=[v if np.isfinite(v) else '—' for v in (xy-r['xy']).tolist()]
   rr.append(dict(n=i,label=r['label'],file=r['file'],geo=r['geo'],val=val,chin=(contours[n][0]-r['contour'][0]).tolist(),edge=r['contour'][1][188:453].tolist()))
   files[r['file']]='../../../'+mid.name+'/'+r['file']
   pairs.append([n,f'{n/30:.3f}',398+n,f'{(398+n)/30:.3f}',mode,i,r['label'],*val])
 data.append(dict(n=n,mode=mode,refs=rr,edge=contours[n][1][188:453].tolist()))
 t=(n-lo)/(hi-lo) if lo!=hi else 0
 linear=xy-((1-t)*np.array(refs[lo][0]['xy'])+t*np.array(refs[hi][0]['xy']))
 trajectory.append([n,f'{n/30:.3f}',398+n,f'{(398+n)/30:.3f}',mode,round(angles[n],4),eyes[n],*quality[n],*xy,*((xy-pos[n-1])[::2][:3] if n else ['']*3),*linear[::2][:3].round(2)])
assert len(files)==37 and len(data)==97
save('frames.csv',['動画F','動画秒','通しF','通し秒','区分','参照F','原画']+[k+'差' for k in names],pairs)
save('trajectory.csv',['動画F','秒','通しF','通し秒','区分','顔向き入力','開眼入力','両画面差','髪鮮鋭度','顎周辺鮮鋭度',*names,'左瞳横移動','右瞳横移動','口横移動','左瞳横差(補間)','右瞳横差(補間)','口横差(補間)'],trajectory)
page=(out/'template.txt').read_text(encoding='utf8')
(out/'index.html').write_text(page.replace('DATA_HERE',json.dumps(data,ensure_ascii=False)).replace('FILES_HERE',json.dumps(files)),encoding='utf8')
sheet=np.zeros((7680,6400,3),np.uint8)
for n,a in enumerate(frames):
 x=n%10*640;y=n//10*768;sheet[y:y+768,x:x+640]=a
assert cv.imwrite(str(out/'frames.webp'),sheet,[cv.IMWRITE_WEBP_QUALITY,101])
def card(im,title):
 b=im[200:384,148:492]
 a=cv.copyMakeBorder(b,34,0,0,0,cv.BORDER_CONSTANT,value=(78,54,34))
 cv.putText(a,title,(10,23),cv.FONT_HERSHEY_SIMPLEX,.55,(255,255,255),1,cv.LINE_AA)
 return a
# Compare all exports using the same face crop and the same reference alignment.
prior=out.parents[2]/'nagi-fullbody-new-art-v3-tracking-v179/preview/turn-audit'
def readcsv(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
def other(filename):
 cap=cv.VideoCapture(str(out.parent/filename))
 assert cap.get(cv.CAP_PROP_FPS)==30
 ims=[cap.read()[1] for _ in range(97)]
 assert not cap.read()[0] and all(im.shape==(768,640,3) for im in ims)
 return ims
solo=other('turn-v180.mp4')
short=other('turn-continuity-v180.mp4')
raw=np.memmap(sys.argv[1],dtype='uint8',mode='r',shape=(567,960,640,3))
unpacked=[cv.resize(im[:384,160:480,::-1],(640,768),interpolation=cv.INTER_LANCZOS4) for im in raw[398:495]]
variants={'通し':frames,'区間':short,'単体':solo,'非圧縮':unpacked}
# Median edge across rows, to distinguish a brief local indentation from motion of the whole chin.
def widths(ims):
 result=[]
 for im in ims:
  xy,y=outline(im)
  left=[];right=[]
  for h in range(324,351):
   x=np.flatnonzero(y>=h)
   left.append(x[0]);right.append(x[-1])
  result.append([*xy,int(np.median(left)),int(np.median(right))])
 return np.array(result)
dims={k:widths(v) for k,v in variants.items()}
previous=readcsv(prior/'contours.csv')
save('exports.csv',['F','秒','通し秒']+[k+t for k in variants for t in cn+['左頬中央値','右頬中央値']],[[n,f'{n/30:.3f}',f'{(398+n)/30:.3f}',*[x for v in dims.values() for x in v[n]]] for n in range(97)])
old=readcsv(prior/'contour-pairs.csv')
assert len(old)==len(chinrefs)==167
review=[]
for a,b in zip(old,chinrefs):
 assert int(a[0])==b[0] and int(a[4])==b[4] and a[5]==b[5]
 review.append([*b[:6],*a[6:],*b[6:],*[int(abs(int(x))-abs(y)) for x,y in zip(a[6:],b[6:])]])
save('versions.csv',['F','秒','通しF','通し秒','原画F','原画']+[v+k for v in ['v179','v180','絶対差の縮小'] for k in cn],review)
for kind,arr in dims.items():
 print(kind,'right330',arr[63:68,5],'right345',arr[63:68,7],'median',arr[63:68,9],'chin',arr[63:68,0])
for start,end in [(63,67),(81,84)]:
 print(start,'before',[int(r[12]) for r in previous[start:end+1]],'after',[r[12] for r in chinrows[start:end+1]])
def panel(im,title):
 pic=cv.resize(im[260:398,211:441],(345,207),interpolation=cv.INTER_CUBIC)
 pic=cv.copyMakeBorder(pic,28,0,0,0,cv.BORDER_CONSTANT,value=(70,50,29))
 return cv.putText(pic,title,(7,20),0,.53,(255,255,255),1,cv.LINE_AA)
def sheet2(name,rows):
 cv.imwrite(str(out/(name+'.jpg')),np.vstack([np.hstack(r) for r in rows]),[cv.IMWRITE_JPEG_QUALITY,97])
sheet2('sequence',[[panel(frames[n],f'F{n}   {n/30:.3f} s') for n in group] for group in [[62,63,64],[65,66,67],[81,82,83],[84,85,86],[94,95,96]]])
oldsheet=cv.imread(str(prior/'frames.png'))
def before(n):
 y,x=divmod(n,10)
 return oldsheet[y*768:y*768+768,x*640:x*640+640]
sheet2('compare',[[panel(im,f'{label}   F{n}   {n/30:.3f} s') for label,im in [('Art',refs[n][0]['im']),('v179',before(n)),('v180',frames[n])]] for n in [50,53,56,59,94]])
sheet2('edges',[[panel(im,f'{label}  F{n}   {n/30:.3f} s') for n,im in [(n,seq(n)) for n in group]] for group in [[63,64,65,66],[81,82,83,84]] for label,seq in [('v179',before),('v180',lambda n:frames[n])]])
sheet2('limits',[[panel(frames[n],f'F{n}   {n/30:.3f} s') for n in group] for group in [[0,1,2],[14,15,16],[32,33,34],[47,48,49],[94,95,96]]])
