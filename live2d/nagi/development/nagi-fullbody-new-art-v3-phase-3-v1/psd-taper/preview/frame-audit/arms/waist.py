from pathlib import Path
import cv2 as cv,numpy as np,sys
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parents[4]/'nagi-fullbody-new-art-v3-tracking-v179/preview/continuity-audit'))
from audit import refs,phase,art
def norm(p,i):
 if p.parent.name=='art' and p.parent.parent.name=='nagi-fullbody-new-art-v3':
    im=cv.imread(str(p),-1).astype(float)
    return np.uint8(np.rint(im[:,:,:3]*im[:,:,3:]/255+np.array([248,245,244])*(1-im[:,:,3:]/255)))
 return cv.warpAffine(art(p,phase(i)),np.float32([[16/15,0,-64/3],[0,16/15,0]]),(640,1024),borderValue=(248,245,244))
import csv
from PIL import Image, ImageFont, ImageDraw
def edge(im):
 g=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
 # First sustained dark run from the light blouse into the waistband.
 a=g[366:420,290:351]<112
 ok=a[:-5]&a[1:-4]&a[2:-3]&a[3:-2]&a[4:-1]&a[5:]
 assert ok.any(axis=0).all()
 ys=366+ok.argmax(axis=0)
 l,c,r=[float(np.median(ys[j:j+5])) for j in [0,28,56]]
 return ys,[l,c,r,c-(l+r)/2]
def panel(im,title):
 ys,v=edge(im)
 pic=cv.resize(im[335:459,226:414],(470,310),interpolation=cv.INTER_CUBIC)
 pts=np.rint(np.c_[np.arange(64,125),ys-335]*2.5).astype('int32')
 cv.line(pic,tuple(pts[2]),tuple(pts[-3]),(40,170,250),2,cv.LINE_AA)
 cv.polylines(pic,[pts],False,(60,226,79),2,cv.LINE_AA)
 canvas=Image.new('RGB',(470,346),'#232838')
 canvas.paste(Image.fromarray(pic[:,:,::-1]),(0,36))
 ImageDraw.Draw(canvas).text((12,4),f'{title}   中央 {v[-1]:+.1f} px',font=ImageFont.truetype('meiryo.ttc',18),fill='white')
 return np.array(canvas)[:,:,::-1]
cap=cv.VideoCapture(str(d.parents[2]/'preview/psd.mp4'))
prev=cv.VideoCapture(str(d.parents[3]/'psd-sleeve-depth/preview/psd.mp4'))
rows=[['通しF','秒','原画','ファイル']+[x+y for x in ('原画','前版','今回') for y in ('左Y','中央Y','右Y','中央の下がり')]]
pics=[]
for i in range(279):
 assert cap.grab() and prev.grab()
 if i<198:continue
 im=cap.retrieve()[1][80:,:640]
 prior=prev.retrieve()[1][80:,:640]
 sec=round((i-198)/30,3)
 for name,p in refs.get(i,[]):
    ref=norm(p,i)
    rows.append([i,sec,name,p.name,*edge(ref)[1],*edge(prior)[1],*edge(im)[1]])
 if i not in refs:rows.append([i,sec,'','',*['']*4,*edge(prior)[1],*edge(im)[1]])
 if i in (198,222,235,248,261):
    ref=norm(refs[i][0][1],i)
    pics.append(np.hstack([panel(ref,f'原画　{sec:.3f}秒'),panel(prior,'前版'),panel(im,f'今回　F{i}')]))
with (d/'waist.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(rows)
assert cv.imwrite(str(d/'waist.png'),np.vstack(pics))
for row in rows[1:]:
 if row[2]:print(*row)

# Compare all poses at the bottom of the bow without obscuring the source.
def tile(im,text):
 canvas=Image.new('RGB',(420,376),'#212637')
 canvas.paste(Image.fromarray(im[297:465,215:425,::-1]).resize((420,336),Image.Resampling.LANCZOS),(0,40))
 ImageDraw.Draw(canvas).text((12,5),text,font=ImageFont.truetype('meiryo.ttc',19),fill='white')
 return np.asarray(canvas)[:,:,::-1]
cap.release()
cap=cv.VideoCapture(str(d.parents[2]/'preview/psd.mp4'))
grid=[]
for i in range(249):
 assert cap.grab()
 if i not in (235,248):continue
 im=cap.retrieve()[1][80:,:640]
 grid.append(np.hstack([tile(norm(p,i),f'{name}　{(i-198)/30:.3f}秒') for name,p in refs[i]]+[tile(im,f'今回　{(i-198)/30:.3f}秒')]))
assert cv.imwrite(str(d/'waist-art.png'),np.vstack(grid))
