from pathlib import Path
import sys,cv2 as cv,numpy as np,csv,json,re
out=Path(__file__).resolve().parent
mid=out.parents[2]/'nagi-fullbody-new-art-v3-turn-midpoints-v1'
clip=out.parent/'continuity-v181-ritsu.mp4'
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

# Visual seeds for the lower dark nose stroke, in the common 640x768 crop.
seed=[(324,318),(321,315),(311,313),(306,312),(299,317),(282,315),(269,311),(259,319),(258,313),(252,314),(256,315),(263,312),(275,311),(299,314),(305,313),(311,313),(313,315),(322,315),(345,315),(346,312),(354,309),(352,315),(359,310),(366,308),(416,318),(392,311),(400,311),(402,311),(401,311),(389,308),(372,310),(356,314),(345,312),(349,311),(344,311),(340,316),(324,318)]
sx=[325,324,324,323,321,315,314,310,307,304,304,302,301,298,293,283,280,278,274,268,260,257,255,254,253,252,254,255,257,261,269,272,275,279,285,295,301,303,304,305,306,307,309,312,315,318,321,324,327,330,332,335,337,338,340,342,345,346,347,348,349,352,357,363,369,376,383,388,393,396,399,401,402,402,401,398,395,391,386,380,373,365,358,352,350,348,346,345,344,343,342,341,338,334,330,327,325]
def points(im,n,guess,label=''):
 g=gray(im);res=[]
 for side in [-1,1]:
  if not label and eyes[n]<1:
   res.extend([None,None]);continue
  a=angles[n];cx=round(325+3.35*a+side*(42-.035*a*a))
  midx=282 if side<0 else 368
  t=gray(frames[0])[265:289,midx-13:midx+13]
  _,conf,_,(u,v)=cv.minMaxLoc(cv.matchTemplate(g[236:304,cx-27:cx+27],t,cv.TM_CCOEFF_NORMED))
  res.extend([cx-14+u,248+v])
 if n==64 and '112' in label:res=[357,284,416,284]
 x,y=guess
 if label and n==64 and '112' in label:return res+[415,315]
 if not label and 19<=n<=29:
  x=[264,260,255,252,251,250,251,253,255,259,263][n-19]
  y=313;pad=4
 else:pad=7 if label else 13
 roi=g[y-9:y+10,x-pad:x+pad+1].astype(float)
 diff=cv.GaussianBlur(roi,(0,0),4)-cv.GaussianBlur(roi,(0,0),.8)
 j,i=np.unravel_index(diff.argmax(),diff.shape)
 return res+[int(x-pad+i),int(y-9+j)]
for (n,r),xy in zip([(n,r) for n in refs for r in refs[n]],seed):
 r['p']=points(r['im'],n,xy,r['label'])
P=[points(im,n,(sx[n],310)) for n,im in enumerate(frames)]

data=[];files={'video':'frames.webp'}
sheet=np.zeros((7680,6400,3),np.uint8)
with (out/'frames.csv').open('w',encoding='utf-8-sig',newline='') as fp:
 w=csv.writer(fp,lineterminator='\n')
 w.writerow(['F','秒','通し秒','参照F','原画','開眼入力','動画左Y','動画右Y','動画鼻X','動画鼻Y','左Y差','右Y差','鼻X差','鼻Y差','鼻の線'])
 for n,p in enumerate(P):
  y=n//10*768;x=n%10*640;sheet[y:y+768,x:x+640]=frames[n]
  items=[]
  for i in sorted({max(i for i in refs if i<=n),min(i for i in refs if i>=n)}):
   for r in refs[i]:
    d=[p[j]-r['p'][j] if p[j]!=None else None for j in (1,3,4,5)]
    f=r['file'];files[f]='../../../'+mid.name+'/'+f
    assert (mid/f).resolve().is_file(),f
    items.append(dict(n=i,file=f,geo=r['geo'],label=r['label'],val=d,edge=r['p']))
    w.writerow([n,f'{n/30:.3f}',f'{(n+398)/30:.3f}',i,r['label'],eyes[n],p[1],*p[3:],*d,'複数候補' if 18<=n<=29 or 50<=n<=54 or 90<=n<=94 else ''])
  data.append(dict(n=n,mode='同時刻' if n in refs else '前後参照',refs=items,edge=p))
assert sum(len(a['refs']) for a in data)==167
assert cv.imwrite(str(out/'frames.webp'),sheet,[cv.IMWRITE_WEBP_QUALITY,101])
t=(out.parents[2]/'nagi-fullbody-new-art-v3-tracking-v180/preview/turn-audit/template.txt').read_text(encoding='utf8')
t=t.replace('v180','v181').replace('頬・顎・口','目・鼻').replace('輪郭線','位置').replace('182,167,286,343.2','182,118,286,343.2')
t=t[:t.index('の下顎')]+'の目と鼻。まばたき中は目を除外。鼻の線が二重のコマでは片方を表示。動画−選択原画（右・下が正）。左右キーで移動。'+t[t.index('<br>'):]
t=t[:t.index(" $('stats')")]+""" $('stats').textContent=['画面左の目 Y','画面右の目 Y','鼻 X','鼻 Y'].map((s,i)=>s+' '+(v[i]??'—')).join(' ／ ')+' px';
"""+t[t.index(' const pair='):]
t=t[:t.index('   g.strokeStyle=color')]+"""   g.strokeStyle=color;
   for(let j=0;j<6;j+=2)if(line[j]!=null){
    g.beginPath();g.arc(line[j],line[j+1],j===4?5:10,0,2*Math.PI);g.stroke()
   }
"""+t[t.index('  }\n }\n });document'):]
(out/'index.html').write_text(t.replace('DATA_HERE',json.dumps(data,ensure_ascii=False)).replace('FILES_HERE',json.dumps(files)),encoding='utf8')
