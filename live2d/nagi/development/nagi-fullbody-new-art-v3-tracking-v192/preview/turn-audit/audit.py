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
# Avoid mistaking the bangs for the far iris during the strongest turns.
track=list(csv.DictReader((out.parent/'face-audit/face.csv').open(encoding='utf-8-sig')))
for n,row in enumerate(track):
 if eyes[n]<1:continue
 for i,key in enumerate(('左','右')):
  cx=round(float(row['Live2D'+key+'虹彩X']))
  b,g,r=frames[n][265:291,cx-11:cx+12].astype(float).transpose(2,0,1)
  mask=(b-g>19)&(b-r>12)&(g>83)&(g<215)
  if mask.sum()>15:
   y,x=np.where(mask)
   pos[n,i*2:i*2+2]=[round(cx-11+x.mean(),1),round(265+y.mean(),1)]
pos=np.round(pos,1)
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
   val=[round(v,1) if np.isfinite(v) else '—' for v in (xy-r['xy']).tolist()]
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
from PIL import Image,ImageDraw,ImageFont
import subprocess
base=Path(sys.argv[1])
prev=np.memmap(base/'compare/continuity-v191.rgb',dtype='uint8',mode='r',shape=(567,960,640,3))[398:495]
def before(n):return cv.resize(prev[n,:384,160:480,::-1],(640,768),interpolation=cv.INTER_LANCZOS4)
font=ImageFont.truetype('meiryob.ttc',21)
proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1200x810','-r','1','-i','-','-vf','fps=30','-pix_fmt','yuv420p','-c:v','libx264','-crf','13','-movflags','+faststart',str(out/'art.mp4')],stdin=subprocess.PIPE)
cards=[];diffs=[]
for n,rr in refs.items():
 for r in rr:
  page=Image.new('RGB',(1200,810),'#142536')
  pen=ImageDraw.Draw(page)
  for j,(a,title) in enumerate(zip([r['im'],frames[n],before(n)],['原画  '+r['label'],'v192   F'+str(n)+'   %.3f 秒'%(n/30),'v191   通し %.3f 秒'%((n+398)/30)])):
   pen.text((400*j+14,14),title,font=font,fill=['#ffd798','#97eedb','#ebf1fc'][j])
   page.paste(Image.fromarray(a[65:705,120:520,::-1]),(j*400,54))
   page.paste(Image.fromarray(cv.resize(a[239:310,178:470],(400,98),interpolation=cv.INTER_CUBIC)[:,:,::-1]),(400*j,705))
  proc.stdin.write(page.tobytes())
  if n in [0,23,47,67,72,94]:page.save(out/f'art-{n}-{rr.index(r) if len(rr)==1 else len(diffs)}.jpg',quality=95,subsampling=0)
  diffs.append([n,r['label'],*list(contours[n][0]-r['contour'][0])])
  cards.append(page.resize((720,486),Image.Resampling.LANCZOS))
proc.stdin.close();assert proc.wait()==0
assert len(cards)==37 and len(pairs)==167
for j in range(0,len(cards),6):
 gallery=Image.new('RGB',(1440,3*486),'#142536')
 for k,card in enumerate(cards[j:j+6]):gallery.paste(card,(720*(k%2),486*(k//2)))
 gallery.save(out/f'gallery-{j//6}.jpg',quality=94,subsampling=0)
cap=cv.VideoCapture(str(out/'art.mp4'))
assert sum(cap.read()[0] for i in range(30*len(cards)+1))==30*len(cards)
solo=np.memmap(base.parent/'phase-2-5-motion-v192/compare/turn-v192.rgb',dtype='uint8',mode='r',shape=(97,960,640,3))
rows=[];strip=[]
for n,rr in refs.items():
 for r in rr:
  pic=Image.new('RGB',(1200,142),'#142536')
  pen=ImageDraw.Draw(pic)
  for j,(im,t) in enumerate(zip([r['im'],cv.resize(solo[n,:384,160:480,::-1],(640,768),interpolation=cv.INTER_LANCZOS4),frames[n]],['原画  '+r['label'],'v192  単体・開眼','v192  通し'])):
   pen.text((400*j+10,6),f'F{n}  '+t,font=font,fill='#f7e4cc')
   pic.paste(Image.fromarray(cv.resize(im[239:310,178:470],(400,98),interpolation=cv.INTER_CUBIC)[:,:,::-1]),(j*400,40))
  strip.append(pic)
  if eyes[n]<1:rows.append(pic)
for j in range(0,len(strip),10):
 gallery=Image.new('RGB',(1200,142*len(strip[j:j+10])),'#142536')
 for k,card in enumerate(strip[j:j+10]):gallery.paste(card,(0,142*k))
 gallery.save(out/f'eyes-{j//10}.jpg',quality=96,subsampling=0)
gallery=Image.new('RGB',(1200,142*len(rows)),'#142536')
for k,card in enumerate(rows):gallery.paste(card,(0,142*k))
gallery.save(out/'blink.jpg',quality=96,subsampling=0)
