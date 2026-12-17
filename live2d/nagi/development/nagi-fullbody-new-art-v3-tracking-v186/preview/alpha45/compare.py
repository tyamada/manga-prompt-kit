from pathlib import Path
import csv,sys,numpy as np,cv2 as cv
w=Path(sys.argv[1]);root=w/'alpha45'
raw=np.memmap(w/'compare/continuity-v186.rgb',mode='r',dtype='uint8',shape=(567,960,640,3))[398:495]
def live(n):return cv.resize(raw[n,:400,160:480,::-1],(640,800),interpolation=cv.INTER_LANCZOS4)
def sections(a,y):
 mask=a[y,:,1]<100
 x=np.flatnonzero(mask)
 return [(int(i[0]),int(i[-1])) for i in np.split(x,np.where(np.diff(x)>1)[0]+1) if len(i)>3]

out=Path(__file__).resolve().parent
scale=1079.880517814267
def vr(folder):
 d=np.load(folder/'screen.npz')
 eyes=d['v'][0,d['iris']]
 origin=(eyes.min(0)+eyes.max(0))/2
 l=d['locks'].mean(3)[:,:,:,[0,2]]
 return (l-origin[[0,2]])*[scale,-scale]+[324,277],origin
z,origin=vr(root/'follow')
release,_=vr(root)
def render(n,folder):
 im=cv.imread(str(folder/f'matched-{n+1:04}.png'))
 assert im.shape[:2]==(1000,600)
 k=scale*.635/1000
 return cv.warpAffine(im,np.array([[k,0,324-300*k],[0,k,277-500*k+(origin[2]-1.374)*scale]]),(640,800),flags=cv.INTER_LANCZOS4,borderValue=(247,238,231))
levels=[460,570,640]
def tracking(img):
 pts=[]
 for y in levels:
  l=[]
  for low,high in [(220,272),(384,430)]:
   x=np.where(img[y-1:y+2,low:high,1].mean(axis=0)<100)[0]+low
   x=max(np.split(x,np.where(np.diff(x)>1)[0]+1),key=len)
   assert len(x)>3,(y,x)
   l.append(.5*(x.min()+x.max()))
  pts.append(l)
 return np.array(pts).T
pos=np.array([tracking(live(i)) for i in range(97)])
def scans(l):
 return np.array([[[np.interp(y,lock[:,1],lock[:,0]) for y in levels] for lock in frame] for frame in l])
on= scans(z)
off=scans(release)
from PIL import Image,ImageDraw,ImageFont
import subprocess
keys=['襟元','胸元','毛先付近']
with (out/'hair.csv').open('w',encoding='utf-8-sig',newline='') as f:
 wr=csv.writer(f,lineterminator='\n')
 wr.writerow(['F','区間秒','通し秒','画面側','高さ','Y','v186 X','alpha45 X','v186正面比','alpha45正面比','解除版X'])
 for n in range(97):
  for i in range(2):
   for j in range(3):
    wr.writerow([n,round(n/30,3),round((398+n)/30,3),'左右'[i],keys[j],levels[j],*np.round([pos[n,i,j],on[n,i,j],pos[n,i,j]-pos[0,i,j],on[n,i,j]-on[0,i,j],off[n,i,j]],2)])
with (out/'locks.csv').open('w',encoding='utf-8-sig',newline='') as f:
 wr=csv.writer(f,lineterminator='\n')
 wr.writerow(['F','区間秒','画面側','断面','X','Y','正面比X','解除版X','解除版Y'])
 for n in range(97):
  for i in range(2):
   for j in [0,6,16,24,32]:
    wr.writerow([n,round(n/30,3),'左右'[i],j,*np.round([*z[n,i,j],z[n,i,j,0]-z[0,i,j,0],*release[n,i,j]],2)])
print('spans',np.ptp(pos,axis=0),np.ptp(on,axis=0),flush=True)
def movie(name,w,h):
 return subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','14','-movflags','+faststart',str(out/name)],stdin=subprocess.PIPE)
inks=['#007976','#b84c29','#203752'];navy=inks[2]
fonts={i:ImageFont.truetype('meiryob.ttc',i) for i in [15,16,18,20,22,24]}
def label(x,y,t,size=18,color=navy,anchor='lm'):
 draw.text((x,y),t,font=fonts[size],anchor=anchor,fill=color)
film=movie('compare.mp4',1320,720)
alt=movie('ending.mp4',880,720)
gallery=Image.new('RGB',(1320,720*3))
for n in range(97):
 ims=live(n),render(n,root/'follow'),render(n,root)
 def panel(im,x,caption,c):
  page.paste(Image.fromarray(im[45:713,104:544,::-1]),(x,52))
  draw.rectangle((x,0,x+439,51),fill=c)
  label(x+220,26,caption,20,'white','mm')
 page=Image.new('RGB',(1320,720),'#f1f5fa');draw=ImageDraw.Draw(page)
 panel(ims[0],0,'Live2D   v186',inks[0])
 panel(ims[1],440,'VR   alpha45   /   追従を維持',inks[1])
 draw.rectangle((880,0,1319,51),fill=navy)
 label(900,26,f'F{n:02}    {n/30:.3f} 秒',20,'white')
 label(1300,26,f'通し {(n+398)/30:.3f} 秒',16,'white','rm')
 label(902,86,'横髪の移動量',24)
 label(902,122,'正面からの横移動   ｜   右が＋   /   px',16)
 for j,key in enumerate(keys):
  y=158+174*j
  draw.rounded_rectangle((896,y,1304,y+160),radius=8,fill='white')
  label(912,y+25,key,20)
  label(1134,y+25,'画面左',16,navy,'mm');label(1240,y+25,'画面右',16,navy,'mm')
  for k,pts in enumerate([pos,on]):
   c=inks[k]
   label(912,y+62+k*56,['v186','alpha45'][k],18,c)
   for i in [0,1]:
    xx=1134+106*i
    val=pts[n,i,j]-pts[0,i,j]
    label(xx,y+62+k*56,f'{val:+.1f}',18,c,'mm')
    yy=y+82+k*56
    draw.line((xx-44,yy,xx+44,yy),fill='#d4dfed',width=3)
    draw.line((xx,yy-4,xx,yy+4),fill=navy,width=1)
    draw.line((xx,yy,xx+val*.90,yy),fill=c,width=4)
    x=round(pts[n,i,j])+440*k-104;v=levels[j]+7
    draw.ellipse((x-4,v-4,x+4,v+4),fill=c,outline='white',width=2)
 film.stdin.write(page.tobytes())
 if n%10==0:sheet=Image.new('RGB',(2640,3600),'#f1f5fa')
 sheet.paste(page,((n%2)*1320,n%10//2*720))
 if n%10==9 or n==96:sheet.save(out/f'hair-{n//10}.webp',quality=92)
 if n in [24,48,72]:gallery.paste(page,(0,[24,48,72].index(n)*720))
 page=Image.new('RGB',(880,720));draw=ImageDraw.Draw(page)
 panel(ims[1],0,f'追従を維持　 F{n:02}',inks[1])
 panel(ims[2],440,f'終端で解除　 {n/30:.3f} 秒',navy)
 alt.stdin.write(page.tobytes())
for pipe in [film,alt]:
 pipe.stdin.close();assert pipe.wait()==0
gallery.save(out/'turns.jpg',quality=95,subsampling=0)
