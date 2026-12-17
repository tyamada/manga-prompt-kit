from pathlib import Path
import cv2 as cv,numpy as np,csv,sys
base,work=map(Path,sys.argv[1:])
tmp=base.parent/'phase-2-5-motion-v186'/'alpha45/follow'
d=np.load(tmp/'screen.npz')
eyes=d['v'][0,d['iris']]
origin=(eyes.min(0)+eyes.max(0))/2
scale=1079.880517814267
def vr(n):
 im=cv.imread(str(tmp/f'matched-{n+1:04}.png'))
 k=scale*.635/1000
 return cv.warpAffine(im,np.array([[k,0,324-300*k],[0,k,277-500*k+(origin[2]-1.374)*scale]]),(640,800),flags=cv.INTER_LANCZOS4,borderValue=(247,238,231))
def live(w,v):
 a=np.memmap(w/f'compare/continuity-v{v}.rgb',mode='r',dtype='uint8',shape=(567,960,640,3))[398:495]
 return lambda n:cv.resize(a[n,:400,160:480,::-1],(640,800),interpolation=cv.INTER_LANCZOS4)
old=live(base,187)
new=live(work,188)
from pathlib import Path
import subprocess
out=Path(__file__).resolve().parents[1]/'preview'
data=list(csv.DictReader((out/'face-audit/face.csv').open(encoding='utf-8-sig')))
def movie(name,size,rate):
 return subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',size,'-r',rate,'-i','-','-vf','fps=30','-c:v','libx264','-crf','13','-pix_fmt','yuv420p','-movflags','+faststart',str(out/name)],stdin=subprocess.PIPE)
def label(im,txt,x,y,scale=.62):
 cv.putText(im,txt,(x,y),cv.FONT_HERSHEY_SIMPLEX,scale,(244,248,253),1,cv.LINE_AA)
def band(h,w):return np.full((h,w,3),(51,33,25),'u1')
movie1=movie('turn-alpha45.mp4','1200x444','30')
movie2=movie('eyes-alpha45.mp4','1716x658','15/2')
header=band(44,1812)
frames=[];gallery=[]
for n in range(97):
 ims=[old(n),new(n),vr(n)]
 a=band(444,1200);b=band(658,1716);line=band(108,1812)
 label(line,f'F{n:02}',17,43);label(line,f'{n/30:.3f}s',9,75,.52)
 for j,(im,title) in enumerate(zip(ims,['Live2D v187','Live2D v188','VR alpha45'])):
  if not n:label(header,title,300+j*572,30,.75)
  a[44:,400*j:400*j+400]=im[52:452,124:524]
  b[46:526,572*j:572*j+572]=cv.resize(im[166:406,181:467],(572,480),interpolation=cv.INTER_CUBIC)
  line[:,96+572*j:668+572*j]=cv.resize(im[248:302,181:467],(572,108),interpolation=cv.INTER_CUBIC)
  b[538:646,572*j:572*j+572]=line[:,96+572*j:668+572*j]
  label(a,title,18+400*j,29,.69);label(b,title,18+572*j,31,.80)
 for pic in [a,b]:label(pic,f'F{n:02}    {n/30:.3f} s',pic.shape[1]-178,30)
 movie1.stdin.write(a.tobytes());movie2.stdin.write(b.tobytes())
 frames.append(line)
 if n in [0,24,44,45,48,49,50,72,93,94]:gallery.append(line)
for p,count,name in [(movie1,97,'turn-alpha45'),(movie2,388,'eyes-alpha45')]:
 p.stdin.close();assert p.wait()==0
 cap=cv.VideoCapture(str(out/(name+'.mp4')))
 assert sum(cap.read()[0] for i in range(count+1))==count
 cap.release()
cv.imwrite(str(out/'eyes.png'),np.vstack([header,*gallery]))
for i in range(0,97,16):
 cv.imwrite(str(out/f'face-audit/eyes-{i:02}.webp'),np.vstack([header,*frames[i:i+16]]),[cv.IMWRITE_WEBP_QUALITY,96])
# For a shut lid, sample at the left and right halves of the stroke.
# The common centre is estimated per eye from the dark line, excluding hair.
def shut(im,mid,direction):
 patch=im[268:303,mid-27:mid+28,1]
 ink=(patch<135).astype('u1')
 _,labels,boxes,centers=cv.connectedComponentsWithStats(ink)
 candidates=[i for i in range(1,len(boxes)) if boxes[i,2]>=26 and boxes[i,3]<21]
 if not candidates:return ['','','']
 mask=labels==max(candidates,key=lambda i:boxes[i,4])
 y,x=np.where(mask)
 u=direction*(x-(x.min()+x.max())*.5)/(x.max()-x.min())
 inner=y[(u>-.38)&(u<-.19)]
 outer=y[(u>.19)&(u<.38)]
 if not len(inner)*len(outer):return ['','','']
 return [int(x.max()-x.min()+1),round(inner.mean()-outer.mean(),2),int(np.max(np.sum(np.diff(np.pad(mask.astype(int),((1,1),(0,0))),axis=0)==1,axis=0)))]
with (out/'closed.csv').open('w',newline='',encoding='utf-8-sig') as f:
 wr=csv.writer(f,lineterminator='\n')
 wr.writerow(['F','秒','画面側','版','暗線幅','目尻側の上がり幅','縦断面の最大暗線数'])
 for n in [46,47,48,94,95,96]:
  for title,im in zip(['v187','v188','alpha45'],[old(n),new(n),vr(n)]):
   for side,mid,direction in [('左',283,-1),('右',367,1)]:
    wr.writerow([n,round(n/30,3),side,title,*shut(im,mid,direction)])
full=np.memmap(work/'compare/continuity-v188.rgb',mode='r',dtype='uint8',shape=(567,960,640,3))
strips=[]
for n in [*range(396,401),*range(490,500)]:
 strip=band(94,806)
 label(strip,f'F{n}',12,55)
 strip[:,86:]=cv.resize(full[n,123:153,232:422,::-1],(720,94),interpolation=cv.INTER_CUBIC)
 strips.append(strip)
cv.imwrite(str(out/'transition.png'),np.vstack(strips))
