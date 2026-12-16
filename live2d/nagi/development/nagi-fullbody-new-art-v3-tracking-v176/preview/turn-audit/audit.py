from pathlib import Path
import sys,cv2 as cv,numpy as np,csv,json,re
out=Path(__file__).resolve().parent
mid=out.parents[2]/'nagi-fullbody-new-art-v3-turn-midpoints-v1'
clip=out.parent/'turn-v176.mp4'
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
frames=[]
while True:
 ok,im=cap.read()
 if not ok:break
 frames.append(im)
assert len(frames)==97 and len(refs)==35
# Track iris centres by template matching near the expected yaw position.
curve=json.loads((out.parents[1]/'runtime/motions/TurnCheck.motion3.json').read_text(encoding='utf8'))['Curves'][0]['Segments']
angles=[curve[1]]+curve[4::3]
assert len(angles)==97
def gray(a):return cv.cvtColor(a,cv.COLOR_BGR2GRAY)
def measure(im,n,label=''):
 a=angles[n];g=gray(im);res=[]
 for side in [-1,1]:
  cx=round(325+3.35*a+side*(42-.035*a*a))
  start=cx-31
  t=gray(frames[0])[265:289,(282 if side<0 else 368)-13:(282 if side<0 else 368)+13]
  score=cv.matchTemplate(g[257:304,start:cx+31],t,cv.TM_CCOEFF_NORMED)
  _,conf,_,(x,y)=cv.minMaxLoc(score)
  res.extend([start+x+13,257+y+12])
 # The full-body F64 alternative shows a much deeper turn. Use visually
 # checked pupil and lip centres for this reference outside the search window.
 if n==64 and '112' in label:
  res=[357,284,416,284,396,345]
 else:
  cx=round((res[0]+res[2])/2)
  roi=g[330:350 if '112' in label else 344,cx-22:cx+23].astype(float)
  ridge=cv.GaussianBlur(roi,(9,9),2)-roi
  ridge[roi<70]=0
  strengths=np.clip(ridge-4,0,28)
  ly=int(strengths.sum(1).argmax())
  patch=strengths[max(0,ly-2):ly+3].max(0)
  hits=np.flatnonzero(patch>=max(3,patch.max()*.18))
  assert len(hits)>0
  res.extend([cx-22+(hits[0]+hits[-1])/2,330+ly])
 m=g<157
 res.extend([round(np.median(np.argmax(m[188:241],axis=1))),round(np.median(639-np.argmax(m[188:241,::-1],axis=1)))])
 return [float(x) for x in res]
pos=np.array([measure(im,n) for n,im in enumerate(frames)])
for n,rr in refs.items():
 for r in rr:r['xy']=measure(r['im'],n,r['label'])
names=['左瞳X','左瞳Y','右瞳X','右瞳Y','口X','口Y','髪の左端X','髪の右端X']
def save(file,header,rows):
 with (out/file).open('w',encoding='utf-8-sig',newline='') as f:
  writer=csv.writer(f,lineterminator='\n')
  writer.writerow(header);writer.writerows(rows)
data=[];pairs=[];trajectory=[]
files={'video':'frames.png'}
for n,xy in enumerate(pos):
 lo=max(i for i in refs if i<=n);hi=min(i for i in refs if i>=n)
 mode='同時刻' if lo==hi else '前後参照'
 rr=[]
 for i in sorted({lo,hi}):
  for r in refs[i]:
   val=(xy-r['xy']).tolist()
   rr.append(dict(n=i,label=r['label'],file=r['file'],geo=r['geo'],val=val))
   files[r['file']]='../../../'+mid.name+'/'+r['file']
   pairs.append([n,f'{n/30:.3f}',mode,i,r['label'],*val])
 data.append(dict(n=n,mode=mode,refs=rr))
 t=(n-lo)/(hi-lo) if lo!=hi else 0
 linear=xy-((1-t)*np.array(refs[lo][0]['xy'])+t*np.array(refs[hi][0]['xy']))
 trajectory.append([n,f'{n/30:.3f}',mode,round(angles[n],4),*xy,*((xy-pos[n-1])[::2][:3] if n else ['']*3),*linear[::2][:3].round(2)])
assert len(files)==37 and len(data)==97
save('frames.csv',['動画F','動画秒','区分','参照F','原画']+[k+'差' for k in names],pairs)
save('trajectory.csv',['動画F','秒','区分','顔向き入力',*names,'左瞳横移動','右瞳横移動','口横移動','左瞳横差(補間)','右瞳横差(補間)','口横差(補間)'],trajectory)
page=(out/'template.txt').read_text(encoding='utf8')
(out/'index.html').write_text(page.replace('DATA_HERE',json.dumps(data,ensure_ascii=False)).replace('FILES_HERE',json.dumps(files)),encoding='utf8')
sheet=np.zeros((7680,6400,3),np.uint8)
for n,a in enumerate(frames):
 x=n%10*640;y=n//10*768;sheet[y:y+768,x:x+640]=a
cv.imwrite(str(out/'frames.png'),sheet)
def card(im,title):
 b=im[200:384,148:492]
 a=cv.copyMakeBorder(b,34,0,0,0,cv.BORDER_CONSTANT,value=(78,54,34))
 cv.putText(a,title,(10,23),cv.FONT_HERSHEY_SIMPLEX,.55,(255,255,255),1,cv.LINE_AA)
 return a
details=[]
for n in [17,23,47,64,72,80]:
 rr=refs[n]
 row=[card(rr[0]['im'],'Art  '+('v85' if '85' in rr[0]['label'] else 'midpoint')),card(frames[n],f'v176   F{n}   {n/30:.3f} s')]
 row.append(card(rr[1]['im'],'Art  v112') if len(rr)>1 else card(frames[n+1],f'v176   F{n+1}   {(n+1)/30:.3f} s'))
 details.append(np.hstack(row))
cv.imwrite(str(out/'details.png'),np.vstack(details))
print(len(pairs),'pairs')
focus=[]
for n in [47,50,53,56,94]:
 r=refs[n][0]
 focus.append(np.hstack([card(r['im'],f'Art   F{n}   {n/30:.3f} s'),card(frames[n],f'v176   F{n}   {n/30:.3f} s')]))
cv.imwrite(str(out/'centre.png'),np.vstack(focus))
