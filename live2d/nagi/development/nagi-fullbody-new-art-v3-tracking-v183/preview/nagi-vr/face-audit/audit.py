from pathlib import Path
import sys,csv,json,cv2 as cv,numpy as np
tmp=Path(sys.argv[1]);out=Path(__file__).resolve().parent
p=out.parent
d=np.load(tmp/'screen.npz')
v=d['v']
tri=d['tri']
scale=1079.880517814267
eyes=v[0,d['iris']]
origin=(eyes.min(0)+eyes.max(0))/2
proj=(v[:,:,[0,2]]-origin[[0,2]])*[scale,-scale]+[324,277]
r=[row for row in csv.reader((p/'positions.csv').open(encoding='utf-8-sig')) if row[0]=='matched']
assert len(r)==97
data=np.array([[float(x or 'nan') for x in row[1:]] for row in r])
assert np.max(abs(proj[:,3213]-data[:,17:19]))<.01
raw=np.memmap(tmp.parent/'compare/continuity-v183.rgb',dtype='uint8',mode='r',shape=(567,960,640,3))[398:495]
def imgs(n):
 a=cv.resize(raw[n,:216,160:480,::-1],(640,432),interpolation=cv.INTER_LANCZOS4)
 im=cv.imread(str(tmp/f'matched-{n+1:04}.png'))
 k=scale*.381/600
 b=cv.warpAffine(im,np.array([[k,0,324-300*k],[0,k,277-300*k+(origin[2]-1.501)*scale]]),(640,432),flags=cv.INTER_LANCZOS4)
 return a,b

templates=[imgs(0)[0][331:346,310:342],imgs(0)[1][339:354,308:340]]
def mouth(im,n,k):
 # Open search around the nose/chin midpoint. Match the two lip strokes.
 x0=round((data[n,9+8*k]+data[n,11+8*k])/2)
 y0=[338,346][k]
 def detail(a):
  g=a[:,:,1].astype('float32')
  return (cv.GaussianBlur(g,(11,11),2)-g).clip(-8,24)
 roi=detail(im[y0-14:y0+15,x0-40:x0+41])
 score=cv.matchTemplate(roi,detail(templates[k]),cv.TM_CCOEFF_NORMED)
 _,peak,_,(x,y)=cv.minMaxLoc(score)
 cx=x0+x-24;cy=y0+y-7
 if k==0:
  g=im[cy-4:cy+5,cx-21:cx+22,1].astype(float)
  dark=np.median(g)-g.min(0)
  hits=np.flatnonzero(dark>=max(4,dark.max()*.32))
  assert hits[-1]-hits[0]>=13,(n,hits)
  cx+=(hits[0]+hits[-1])/2-21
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
def vr(n):
 m=np.zeros((432*3,640*3),'uint8')
 for poly in (proj[n,tri]*3).round().astype('int32'):cv.fillConvexPoly(m,poly,1)
 return m
rows=[];edges=[];faces=[]
for n in range(97):
 a,b=imgs(n)
 faces.append((a,b))
 l=live(a,n);v3=vr(n)
 line=np.array([[*bounds(l,round(277+(data[n,12]-277)*h)),*(bounds(v3,round(3*(277+(data[n,20]-277)*h)))/3)] for h in np.arange(.50,.952,.01)])
 edges.append(line)
 rows.append([*mouth(a,n,0),*mouth(b,n,1),*bounds(l,330),*(bounds(v3,990)/3),*bounds(l,350),*(bounds(v3,1050)/3)])
rows=np.array(rows);edges=np.array(edges)
for n,p in enumerate(data):
 if p[4]>0:continue
 im=faces[n][0][271:285].astype(float)
 b,g,r=im.transpose(2,0,1)
 score=((b-g>19)&(b-r>12)&(g>83)&(g<215)).sum(0)
 for j in [5,7]:
  x=round(p[j]);x=236 if j==5 and n in (23,25) else x
  u=np.arange(x-15,x+16);w=score[u]
  assert w.sum()>25,(n,j)
  p[j]=np.round(np.average(u,weights=w),1)

from PIL import Image,ImageDraw,ImageFont
import subprocess
# Use the lower cheeks and jaw only. Do not measure hair motion.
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
def panel(n):
 global d
 page=Image.new('RGB',(1284,528),'#f2f5fa')
 d=ImageDraw.Draw(page)
 d.rectangle((0,0,1283,53),fill=ink)
 text(20,26,'瀬尾 凪   /   顔の左右往復',23,'white')
 text(1262,26,f'F{n:02}     {n/30:.3f} s     ｜     通し {(n+398)/30:.3f} s',20,'white','rm')
 for j,name in enumerate(['Live2D   v183','VR   α44   /   振れ幅合わせ','目・鼻・口・顎の重ね合わせ']):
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
 vals=summary[n]
 for j,(label,ix) in enumerate([('両目の中心 X',10),('鼻 X',4),('口 X',6),('顎先 X',8),('顎先 Y',9),('下顎の幅',16)]):
  x=12+210*j
  text(x+100,411,label,16,ink,'mm')
  text(x+100,447,'—' if vals[ix]==None else f'{vals[ix]:+.1f} px',23,ink,'mm')
 text(642,495,'Live2D − VR    ｜    右・下・広い方向が ＋    ｜    まばたき中は虹彩を除外    ｜    幅は目から顎先までの76％の高さで測定',16,ink,'mm')
 return page
proc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1284x528','-r','15/2','-i','-','-vf','fps=30','-pix_fmt','yuv420p','-c:v','libx264','-crf','13','-movflags','+faststart',str(out/'face-slow.mp4')],stdin=subprocess.PIPE)
gallery=Image.new('RGB',(1284,528*4))
for n in range(97):
 page=panel(n);proc.stdin.write(page.tobytes())
 if n in [12,24,72,84]:gallery.paste(page,(0,[12,24,72,84].index(n)*528))
 if n%10==0:sheet=Image.new('RGB',(1284*2,528*5))
 sheet.paste(page,((n%2)*1284,(n%10//2)*528))
 if n%10==9 or n==96:sheet.save(out/f'view-{n//10}.webp',quality=92)
proc.stdin.close();assert proc.wait()==0
gallery.save(out/'highlights.jpg',quality=94,subsampling=0)
cap=cv.VideoCapture(str(out/'face-slow.mp4'));assert sum(cap.read()[0] for _ in range(389))==388
