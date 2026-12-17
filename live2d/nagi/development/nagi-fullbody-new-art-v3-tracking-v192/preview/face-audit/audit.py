from pathlib import Path
import cv2 as cv,numpy as np,csv,json,sys
base,work=map(Path,sys.argv[1:3])
out=Path(__file__).resolve().parents[2]
dest=out/'preview'
source=out.parent/out.name.replace('192','183')/'preview/nagi-vr'
tmp=base.parent/'phase-2-5-motion-v186'/'alpha45/follow'
data=np.array([[float(x or 'nan') for x in row[1:]] for row in csv.reader((source/'positions.csv').open(encoding='utf-8-sig')) if row[0]=='matched'])
d=np.load(tmp/'screen.npz')
eyes=d['v'][0,d['iris']]
origin=(eyes.min(0)+eyes.max(0))/2
scale=1079.880517814267
def read(folder,ver):
 return np.memmap(folder/f'compare/continuity-v{ver}.rgb',dtype='uint8',mode='r',shape=(567,960,640,3))[398:495]
trial='--quick' in sys.argv
raw=np.memmap(work/'compare/trial.rgb',dtype='uint8',mode='r',shape=(97,960,640,3)) if trial else read(work,192)

ref=list(csv.DictReader((source/'face-audit/face.csv').open(encoding='utf-8-sig')))
motion=json.loads((out/'runtime/motions/TurnCheck.motion3.json').read_text(encoding='utf8'))
nose=next(c for c in motion['Curves'] if c['Id']=='ParamNagiNoseX')['Segments'][1::3]
offset=next(c for c in motion['Curves'] if c['Id']=='ParamNagiLipTurn')['Segments'][1::3]
def imgs(n):
 a=cv.resize(raw[n,:216,160:480,::-1],(640,432),interpolation=cv.INTER_LANCZOS4)
 im=cv.imread(str(tmp/f'matched-{n+1:04}.png'))
 k=scale*.635/1000
 b=cv.warpAffine(im,np.array([[k,0,324-300*k],[0,k,277-500*k+(origin[2]-1.374)*scale]]),(640,432),flags=cv.INTER_LANCZOS4)
 return a,b

templates=[imgs(0)[0][331:346,310:342],imgs(0)[1][339:354,308:340]]
def mouth(im,n,k):
 # Match lip strokes within a local search window.
 x0=round(float(ref[n]['Live2D口X'])+324+nose[n]-data[n,9]+offset[n]) if k==0 else round((data[n,17]+data[n,19])/2)
 y0=[338,346][k]
 def detail(a):
  g=a[:,:,1].astype('float32')
  return (cv.GaussianBlur(g,(11,11),2)-g).clip(-8,24)
 roi=detail(im[y0-14:y0+15,x0-40:x0+41])
 score=cv.matchTemplate(roi,detail(templates[k]),cv.TM_CCOEFF_NORMED)
 _,peak,_,(x,y)=cv.minMaxLoc(score)
 cx=x0+x-24;cy=y0+y-7
 if k==0:
  g=im[cy-4:cy+5,cx-16:cx+17,1].astype(float)
  dark=np.median(g)-g.min(0)
  hits=np.flatnonzero(dark>=max(4,dark.max()*.32))
  assert hits[-1]-hits[0]>=12,(n,cx,cy,x0,hits)
  cx+=(hits[0]+hits[-1])/2-16
 return np.array([cx,cy,round(peak,3)])
def live(im,n):
 b,g,r=im.astype('int16').transpose(2,0,1)
 m=((g>193)&(r-g>13)&(r>225)&(b<231)).astype('uint8')
 m[:297]=0;m[387:]=0
 m=cv.morphologyEx(m,cv.MORPH_OPEN,np.ones((5,5),np.uint8))
 _,lab,stats,_=cv.connectedComponentsWithStats(m)
 j=1+np.argmax(stats[1:,cv.CC_STAT_AREA])
 return lab==j
def bounds(m,y):
 a=np.where(m[y-1:y+2].sum(0)>=2)[0]
 return np.array([a[0],a[-1]])

def metrics(a,n):
 m=live(a,n)
 y=431-np.argmax(m[::-1],axis=0);y[~m.any(0)]=0
 y=np.median(np.stack([np.roll(y,j) for j in range(-2,3)]),axis=0)
 cx=np.median(np.where(y>=y.max()-1))
 l,r=bounds(m,round(277+.76*(y.max()-277)))
 pos=round(324+nose[n])
 roi=a[303:322,pos-10:pos+11,1].astype(float)
 weights=(206-roi).clip(0,65)
 assert weights.sum()>0
 nx=pos-10+np.average(np.arange(21),weights=weights.sum(0))
 count=cv.connectedComponentsWithStats((roi<206).astype('uint8'))[2][1:,-1]
 parts=sum(count>=3)
 iris=[]
 for label,mid in [('左',282),('右',368)]:
  if data[n,4]>0:
   iris.extend([np.nan,np.nan]);continue
  px=round(float(ref[n]['Live2D'+label+'虹彩X'])+324+nose[n]-data[n,9])
  im=a[271:285].astype(float)
  b,g,r0=im.transpose(2,0,1)
  score=((b-g>19)&(b-r0>12)&(g>83)&(g<215)).sum(0)
  u=np.arange(px-15,px+16)
  ix=np.average(u,weights=score[u])
  t=templatesEye[:,mid-16:mid+16]
  corr=cv.matchTemplate(cv.cvtColor(a[236:311,px-32:px+32],cv.COLOR_BGR2GRAY),t,cv.TM_CCOEFF_NORMED)
  _,_,_,(dx,dy)=cv.minMaxLoc(corr)
  left,c,right=corr[dy-1:dy+2,dx]
  iris.extend([ix,dy+252+.5*(left-right)/(left+right-2*c)])
 data[n,5:13]=[*iris,nx,303+np.average(np.arange(19),weights=weights.sum(1)),cx,y.max()]
 assert parts==1,(n,parts)
 return [mouth(a,n,0)[0],nx,cx,y.max(),r-l,(iris[0]+iris[2])/2,iris[1],iris[3],parts]
templatesEye=cv.cvtColor(imgs(0)[0][261:293],cv.COLOR_BGR2GRAY)

def ear(im,j):
 # Work from the outside in at eye height. Mirror the screen-right side.
 r=im[:,::-1] if j else im
 b,g,red=r.astype('int16').transpose(2,0,1)
 skin=(red>155)&(red-g>13)&(red-b>26)&(g>102)
 crop=skin[258:320,172:277].astype('uint8')
 crop=cv.morphologyEx(crop,cv.MORPH_OPEN,np.ones((3,3),np.uint8))
 xs=np.array([np.flatnonzero(row)[0]+172 for row in crop[19:35] if row.any()])
 assert len(xs)>12
 x=round(np.median(xs))
 y,u=np.where(crop[:,x-172-4:x-172+15])
 return [639-x if j else x,int(y.min()+258),int(y.max()+258)]

if trial:
 rows=[]
 for n in range(97):
  a,b=imgs(n)
  vals=metrics(a,n)
  mm=live(a,n)
  side=int(10<=n<=37)
  edge=bounds(mm,round(277+.60*(vals[3]-277)))[1-side]
  rows.append([*data[n,5:13],*vals,mouth(a,n,0)[1],ear(a,int(n<48))[0],edge])
 np.savetxt(work/'trial.csv',rows,delimiter=',')
 sys.exit()
out=Path(__file__).resolve().parent
v=d['v'];tri=d['tri'][:3288]
prior=np.load(base.parent/'phase-2-5-motion-v183'/'nagi-vr/screen.npz')
assert np.array_equal(tri,prior['tri']) and np.allclose(v,prior['v'],atol=1e-6)
metrics45=np.loadtxt(tmp/'metrics.csv',delimiter=',',usecols=range(1,16))
assert metrics45.shape==(97,15) and not metrics45[:,-4:].any()
data[:,13:21]=metrics45[:,3:11]

proj=(v[:,:,[0,2]]-origin[[0,2]])*[scale,-scale]+[324,277]
assert np.max(abs(proj[:,3213]-data[:,17:19]))<.01
def vr(n):
 m=np.zeros((432*3,640*3),'uint8')
 for poly in (proj[n,tri]*3).round().astype('int32'):cv.fillConvexPoly(m,poly,1)
 return m
rows=[];edges=[];faces=[]
for n in range(97):
 a,b=imgs(n)
 metrics(a,n)
 faces.append((a,b))
 l=live(a,n);v3=vr(n)
 line=np.array([[*bounds(l,round(277+(data[n,12]-277)*h)),*(bounds(v3,round(3*(277+(data[n,20]-277)*h)))/3)] for h in np.arange(.50,.952,.01)])
 edges.append(line)
 rows.append([*mouth(a,n,0),*mouth(b,n,1),*bounds(l,330),*(bounds(v3,990)/3),*bounds(l,350),*(bounds(v3,1050)/3)])
rows=np.array(rows);edges=np.array(edges)
from PIL import Image,ImageDraw,ImageFont
import subprocess
# Use the lower cheeks and jaw only. The companion comparison measures hair separately.
def edge(n,j):
 p=data[n]
 cy=p[12+8*j]
 return np.array([[edges[n,i,j*2:j*2+2][k],277+(cy-277)*(.5+i/100)] for k in range(2) for i in (range(26,46) if k==0 else range(45,25,-1))])
def marks(n,k):
 a=data[n,5+8*k:13+8*k].reshape(4,2)
 return np.vstack([a[:3],rows[n,3*k:3*k+2],a[3]])
def lines(n,k):
 a=edge(n,k)
 return np.vstack([a[:20],marks(n,k)[4],a[20:]])
def measure(n,k):
 a=marks(n,k);g=edges[n,26,2*k:2*k+2]
 return np.r_[a.ravel(),a[:2,0].mean(),a[1,0]-a[0,0],a[3,0]-a[:2,0].mean(),a[3,0]-a[4,0],*g,g[1]-g[0],a[4,1]-277]
summary=[]
with (out/'face.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['F','区間秒','通し秒','閉眼量']+[m+x for m in ['Live2D','VR','差'] for x in [k+j for k in ['左虹彩','右虹彩','鼻','口','顎先'] for j in 'XY']+['両目中心X','虹彩間隔','口と両目中心の横差','口と顎先の横差','輪郭76%左X','輪郭76%右X','輪郭76%幅','目の基準線から顎先まで']])
 for n in range(97):
  a,b=measure(n,0),measure(n,1)
  if data[n,4]>0:
   a[:4]=np.nan;b[:4]=np.nan;a[10:13]=np.nan;b[10:13]=np.nan
  w.writerow([n,f'{n/30:.3f}',f'{(n+398)/30:.3f}',data[n,4],*['' if np.isnan(x) else round(x,2) for x in np.r_[a,b,a-b]]])
  summary.append([None if np.isnan(v) else round(v,1) for v in a-b])
assert np.nanmax(abs(np.diff(data[:,[5,7]],axis=0)))<8
pal=['#007975','#b44620'];ink='#172e45'
font={i:ImageFont.truetype('meiryob.ttc',i) for i in (14,16,18,20,23)}
def text(x,y,t,size=18,c=ink,anchor='lm'):d.text((x,y),t,font=font[size],fill=c,anchor=anchor)
def xy(p,j=2):
 return (int(12+424*j+(p[0]-189)*412/270),int(109+(p[1]-231)*412/270))
def point(pt,c):
 x,y=pt;d.ellipse((x-4,y-4,x+4,y+4),outline='white',fill=c,width=1)
def cheek(n,k):
 # Compare only the exposed cheek on the side of the turn, away from side locks.
 if abs(data[n,3])<15:return []
 j=int(data[n,3]>0)
 path=[]
 for i in range(6,27):
  yVR=round(277+(data[n,20]-277)*(.50+i/100))
  xVR=round(edges[n,i,2+j])
  if faces[n][1][yVR,xVR+(-3 if j else 3),1]<140:return []
  path.append([edges[n,i,2*k+j],277+(data[n,12+k*8]-277)*(.50+i/100)])
 return path
with (out/'cheek.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['F','区間秒','向き','目から顎までの割合','Live2D X','VR X','差X','顎先からの横差の差'])
 for i in range(97):
  for j,(a,b) in enumerate(zip(cheek(i,0),cheek(i,1))):
   w.writerow([i,f'{i/30:.3f}','右' if data[i,3]>0 else '左',(56+j)/100,round(a[0],2),round(b[0],2),round(a[0]-b[0],2),round(a[0]-b[0]-data[i,11]+data[i,19],2)])
with (out/'jaw.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['F','秒','目から顎の割合','v192左','v192右','VR左','VR右','幅差','顎基準左差','顎基準右差'])
 for n in range(97):
  for i in range(26,46):
   l,r,L,R=edges[n,i]
   dx=data[n,11]-data[n,19]
   w.writerow([n,round(n/30,3),(.5+i/100),*np.round([l,r,L,R,r-l-R+L,l-L-dx,r-R-dx],2)])
ears=[]
for n,(a,b) in enumerate(faces):
 j=int(n<48)
 ears.append([*ear(a,j),*ear(b,j)])
with (out/'ears.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['F','区間秒','通し秒','測定側','v192耳外縁X','VR耳外縁X','差X','v192前コマ比','VR前コマ比','v192外側上端Y','VR外側上端Y','上端差Y','v192外側下端Y','VR外側下端Y'])
 for n,(x,y,t,X,Y,T) in enumerate(ears):
  w.writerow([n,round(n/30,3),round((n+398)/30,3),'画面右' if n<48 else '画面左',x,X,x-X,*([x-ears[n-1][0],X-ears[n-1][3]] if n not in [0,48] else ['','']),y,Y,y-Y,t,T])
def panel(n):
 global d
 page=Image.new('RGB',(1284,528),'#f2f5fa')
 d=ImageDraw.Draw(page)
 d.rectangle((0,0,1283,53),fill=ink)
 text(20,26,'瀬尾 凪   /   顔の左右往復',23,'white')
 text(1262,26,f'F{n:02}     {n/30:.3f} s     ｜     通し {(n+398)/30:.3f} s',20,'white','rm')
 for j,name in enumerate(['Live2D   v192','VR   α45   /   振れ幅合わせ','耳・目・鼻・口・輪郭']):
  x=12+424*j
  d.rectangle((x,65,x+411,108),fill=(pal+[ink])[j])
  text(x+206,87,name,18,'white','mm')
  if j<2:
   face=faces[n][j][231:411,189:459,::-1]
   page.paste(Image.fromarray(face).resize((412,275),Image.Resampling.LANCZOS),(x,109))
  else:
   d.rectangle((x,109,x+411,383),fill='white')
   for y in [277,315,345,373]:
    d.line([xy((189,y)),xy((458,y))],fill='#d4dfe7')
   d.line([xy((324,232)),xy((324,410))],fill='#d4dfe7')
   for k in [1,0]:
    a=marks(n,k)
    col=pal[k]
    d.line([xy(t) for t in lines(n,k)],fill=col,width=3)
    if cheek(n,k):d.line([xy(t) for t in cheek(n,k)],fill=col,width=3)
    if data[n,4]==0:d.line([xy(t) for t in a[:2]],fill=col,width=2)
    for m,t in enumerate(a):
     if m<2 and data[n,4]>0:continue
     point(xy(t),col)
    xx,yy=xy(a[3]);d.line((xx-15,yy,xx+15,yy),fill=col,width=3)
 for k in (1,0):
  u,v,t=ears[n][3*k:3*k+3]
  xx,yy=xy((u,285),k)
  d.line((xx,yy-11,xx,yy+11),fill='white',width=5)
  d.line((xx,yy-11,xx,yy+11),fill=pal[k],width=3)
  d.line([xy((u,v)),xy((u,t))],fill=pal[k],width=3)
  point(xy((u,285)),pal[k])
 vals=summary[n]+[ears[n][0]-ears[n][3]]
 for j,(label,ix) in enumerate([('両目の中心 X',10),(('右耳' if n<48 else '左耳')+' 外縁 X',18),('口 X',6),('顎先 X',8),('顎先 Y',9),('下顎の幅',16)]):
  x=12+210*j
  text(x+100,411,label,16,ink,'mm')
  text(x+100,447,'—' if vals[ix]==None else f'{vals[ix]:+.1f} px',23,ink,'mm')
 text(642,495,'Live2D − VR    ｜    右・下・広い方向が ＋    ｜    耳の左右は画面基準    ｜    閉眼中は虹彩を除外    ｜    下顎幅は76％の高さ',16,ink,'mm')
 return page
proc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1284x528','-r','15/2','-i','-','-vf','fps=30','-pix_fmt','yuv420p','-c:v','libx264','-crf','13','-movflags','+faststart',str(out/'face.mp4')],stdin=subprocess.PIPE)
gallery=Image.new('RGB',(1284,528*4))
for n in range(97):
 page=panel(n);proc.stdin.write(page.tobytes())
 if n in [17,24,64,84]:gallery.paste(page,(0,[17,24,64,84].index(n)*528))
 if n%10==0:sheet=Image.new('RGB',(1284*2,528*5))
 sheet.paste(page,((n%2)*1284,(n%10//2)*528))
 if n%10==9 or n==96:sheet.save(out/f'view-{n//10}.webp',quality=92)
proc.stdin.close();assert proc.wait()==0
gallery.save(out/'highlights.jpg',quality=94,subsampling=0)
cap=cv.VideoCapture(str(out/'face.mp4'));assert sum(cap.read()[0] for _ in range(389))==388
