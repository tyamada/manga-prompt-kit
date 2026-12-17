from pathlib import Path
import cv2 as cv,numpy as np,csv,json,sys
base,work=map(Path,sys.argv[1:])
out=Path(__file__).resolve().parents[1]
dest=out/'preview'
source=out.parent/out.name.replace('184','183')/'preview/nagi-vr'
tmp=base/'nagi-vr'
data=np.array([[float(x or 'nan') for x in row[1:]] for row in csv.reader((source/'positions.csv').open(encoding='utf-8-sig')) if row[0]=='matched'])
d=np.load(tmp/'screen.npz')
eyes=d['v'][0,d['iris']]
origin=(eyes.min(0)+eyes.max(0))/2
scale=1079.880517814267
def read(folder,ver):
 return np.memmap(folder/f'compare/continuity-v{ver}.rgb',dtype='uint8',mode='r',shape=(567,960,640,3))[398:495]
raw=read(work,184)
old=read(base,183)
ref=list(csv.DictReader((source/'face-audit/face.csv').open(encoding='utf-8-sig')))
motion=json.loads((out/'runtime/motions/TurnCheck.motion3.json').read_text(encoding='utf8'))
nose=next(c for c in motion['Curves'] if c['Id']=='ParamNagiNoseX')['Segments'][1::3]
offset=next(c for c in motion['Curves'] if c['Id']=='ParamNagiLipTurn')['Segments'][1::3]
def imgs(n):
 a=cv.resize(raw[n,:216,160:480,::-1],(640,432),interpolation=cv.INTER_LANCZOS4)
 im=cv.imread(str(tmp/f'matched-{n+1:04}.png'))
 k=scale*.381/600
 b=cv.warpAffine(im,np.array([[k,0,324-300*k],[0,k,277-300*k+(origin[2]-1.501)*scale]]),(640,432),flags=cv.INTER_LANCZOS4)
 return a,b

templates=[imgs(0)[0][331:346,310:342],imgs(0)[1][339:354,308:340]]
def mouth(im,n,k):
 # Open search around the nose/chin midpoint. Match the two lip strokes.
 x0=round(float(ref[n]['Live2D口X'])+324+nose[n]-data[n,9]+offset[n])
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
 return [mouth(a,n,0)[0],nx,cx,y.max(),r-l,(iris[0]+iris[2])/2,iris[1],iris[3],parts]
templatesEye=cv.cvtColor(imgs(0)[0][261:293],cv.COLOR_BGR2GRAY)
names=['口X','鼻X','顎先X','顎先Y','輪郭76%幅','両目中心X','左虹彩Y','右虹彩Y']
import subprocess
movie=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','bgr24','-s','1440x448','-r','15','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','13','-movflags','+faststart',str(dest/'v183-v184-alpha44.mp4')],stdin=subprocess.PIPE)
result=[];grid=[]
for n in range(97):
 a,b=imgs(n)
 prev=cv.resize(old[n,:216,160:480,::-1],(640,432),interpolation=cv.INTER_LANCZOS4)
 row=metrics(a,n)
 def values(k):return [float(ref[n][k+x] or 'nan') for x in names]
 result.append([n,n/30,*values('Live2D'),*row[:-1],*values('VR'),row[-1]])
 panels=[]
 for title,img in zip(['v183','v184','VR alpha44'],[prev,a,b]):
  panel=cv.copyMakeBorder(img[28:428,80:560],48,0,0,0,cv.BORDER_CONSTANT,value=(80,94,16) if title=='v184' else (63,44,30))
  cv.putText(panel,f'{title}   F{n:02d}   {n/30:.3f}s',(18,32),cv.FONT_HERSHEY_DUPLEX,.77,(255,255,255),1,cv.LINE_AA)
  panels.append(panel)
 movie.stdin.write(np.hstack(panels).tobytes())
 if n in [12,24,48,60,65,80,84]:
  cells=[]
  for title,img in zip(['v183','v184','VR alpha44'],[prev,a,b]):
   cell=cv.copyMakeBorder(img[207:408,140:508],35,0,0,0,cv.BORDER_CONSTANT,value=(63,44,30))
   cv.putText(cell,f'{title}    {n/30:.3f}s',(15,24),cv.FONT_HERSHEY_DUPLEX,.61,(255,255,255),1,cv.LINE_AA)
   cells.append(cell)
  grid.append(np.hstack(cells))
movie.stdin.close()
assert movie.wait()==0
cv.imwrite(str(dest/'comparison.jpg'),np.vstack(grid),[cv.IMWRITE_JPEG_QUALITY,96])
with (dest/'metrics.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['F','秒']+[k+x for k in ['v183','v184','VR'] for x in names]+['鼻線成分数'])
 for row in result:w.writerow(['' if np.isnan(x) else round(x,3) for x in row])
a=np.array(result)
print('nose',np.where(a[:,-1]!=1), 'eyes',np.nanmin(a[:,16:18],0),np.nanmax(a[:,16:18],0))
for i in (2,10):
 x=a[:,i:i+8]
 print('mouth',abs(x[12:37,0]-a[12:37,18]).mean(),'chin',x[60:86,3],'width',x[43:56,4].mean(),'right', (x-a[:,18:26])[[60,84]])
