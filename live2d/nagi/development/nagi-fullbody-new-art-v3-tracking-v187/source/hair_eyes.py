from pathlib import Path
import cv2 as cv,numpy as np,csv,sys
base,work=map(Path,sys.argv[1:])
tmp=base/'alpha45/follow'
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
old=live(base,186)
import subprocess
new=live(work,187)
out=Path(__file__).resolve().parents[1]/'preview'
ref=out.parents[1]/'nagi-fullbody-new-art-v3-tracking-v186/preview/alpha45'
face=list(csv.DictReader((out/'face-audit/face.csv').open(encoding='utf-8-sig')))
hair=list(csv.DictReader((ref/'hair.csv').open(encoding='utf-8-sig')))
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1320x704','-r','30','-i','-','-c:v','libx264','-crf','13','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'turn-alpha45.mp4')],stdin=subprocess.PIPE)
def label(img,t,x,y,s=.58):
 cv.putText(img,t,(x,y),cv.FONT_HERSHEY_SIMPLEX,s,(243,248,250),1,cv.LINE_AA)
rows=[];gallery=[];sheets=[];locks=[]
for n in range(97):
 imgs=[old(n),new(n),vr(n)]
 pane=np.full((704,1320,3),(49,34,29),'u1')
 for j,(im,title) in enumerate(zip(imgs,['v186','v187','VR alpha45'])):
  pane[42:,440*j:440*j+440]=im[56:718,104:544]
  label(pane,title,16+j*440,28,.7)
 label(pane,f'F{n:02}   {n/30:.3f} s',1130,28)
 p.stdin.write(pane.tobytes())
 if n in [24,72]:locks.append(pane)
 # Track each lock near its predicted centre, excluding the green ribbon.
 for i,row in enumerate(hair[6*n:6*n+6]):
  y=int(row['Y'])
  aim=[246,234,244,403,416,407][i]+float(row['alpha45正面比'])*[.68,.84,.85][i%3]*min(1,n/5,(96-n)/6)
  u=round(aim)
  b,g,r=imgs[1][y-1:y+2,u-30:u+31].mean(axis=0).T
  xs=np.where((g<145)&(r>g-25))[0]+u-30
  seg=max(np.split(xs,np.where(np.diff(xs)>1)[0]+1),key=len)
  assert len(seg)>5,(n,i)
  center=(int(seg[0])+int(seg[-1]))/2
  u=[246,234,244,403,416,407][i]
  b,g,r=imgs[0][y-1:y+2,u-24:u+25].mean(axis=0).T
  xs=np.where((g<145)&(r>g-25))[0]+u-24
  seg=max(np.split(xs,np.where(np.diff(xs)>1)[0]+1),key=len)
  prev=(int(seg[0])+int(seg[-1]))/2
  rows.append([n,round(n/30,3),row['画面側'],row['高さ'],prev-rows[i][8] if n else 0,center-rows[i][7] if n else 0,row['alpha45正面比'],center,prev])
 # Every row retains both inner and outer corners, also during blinks.
 line=np.full((108,1240,3),(49,34,29),'u1')
 label(line,f'F{n:02}',14,42,.68);label(line,f'{n/30:.3f}s',9,75,.5)
 for j,im in enumerate(imgs[1:]):
  line[:,96+572*j:668+572*j]=cv.resize(im[248:302,181:467],(572,108),interpolation=cv.INTER_CUBIC)
 sheets.append(line)
 if n in [0,12,24,47,48,49,65,72,93,94]:gallery.append(line)
p.stdin.close();assert p.wait()==0
header=np.full((44,1240,3),(60,44,39),'u1')
label(header,'Live2D v187',305,30,.75);label(header,'VR alpha45',886,30,.75)
cv.imwrite(str(out/'eyes.png'),np.vstack([header,*gallery]))
for i in range(0,97,16):
 cv.imwrite(str(out/f'face-audit/eyes-{i:02}.webp'),np.vstack([header,*sheets[i:i+16]]),[cv.IMWRITE_WEBP_QUALITY,95])
cv.imwrite(str(out/'locks.jpg'),np.vstack(locks),[cv.IMWRITE_JPEG_QUALITY,96])
with (out/'locks.csv').open('w',encoding='utf-8-sig',newline='') as f:
 wr=csv.writer(f,lineterminator='\n');wr.writerow(['F','秒','画面側','高さ','v186正面比','v187正面比','alpha45正面比','v187 X','v186 X']);wr.writerows(rows)
v=np.array([r[4:7] for r in rows],float).reshape(97,2,3,3)
print('MAE',np.abs(v[:,:,:,:2]-v[:,:,:,2:]).mean((0,1)).round(2))
print('steps',np.abs(np.diff(v[:,:,:,1],axis=0)).max(0),'return',v[90:,:,:,1])
