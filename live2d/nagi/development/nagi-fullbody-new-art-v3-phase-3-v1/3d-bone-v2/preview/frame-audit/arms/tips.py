from pathlib import Path
import csv,sys,cv2 as cv,numpy as np
from PIL import Image,ImageDraw,ImageFont
dst=Path(__file__).resolve().parent
sys.path.insert(0,str(dst.parents[4]/'nagi-fullbody-new-art-v3-tracking-v179/preview/continuity-audit'))
from audit import refs,idle,art,target,phase,starts,ends,jp
def norm(p,k):
 if p==idle or p.parent.name=='art' and p.parent.parent.name=='nagi-fullbody-new-art-v3':
    im=cv.imread(str(p),-1).astype(float)
    return np.uint8(np.rint(im[:,:,:3]*im[:,:,3:]/255+np.array([248,245,244])*(1-im[:,:,3:]/255)))
 return cv.warpAffine(art(p,k),np.float32([[16/15,0,-64/3],[0,16/15,0]]),(640,1024),borderValue=(248,245,244))

import csv
with (dst/'digits.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))[1:]
out=[['F','動作','秒','本人側','指','原画','原画X','原画Y','モデルX','モデルY','位置差','局所IoU','肌面積原画','肌面積動画','輪郭距離']]
def skin(pic,xy):
 x,y=np.rint(np.array(xy,float)).astype(int)
 b,g,r=pic[y-12:y+13,x-12:x+13].astype(int).transpose(2,0,1)
 return np.uint8((r>139)&(r-g>13)&(r-b>17))*255
def edge(a):return cv.morphologyEx(a,cv.MORPH_GRADIENT,np.ones((3,3),np.uint8))
def dist(a,b):return cv.distanceTransform(255-b,cv.DIST_L2,5)[a>0].mean()
cam=cv.VideoCapture(str(dst.parents[1]/'psd.mp4'))
for i in range(567):
 assert cam.grab()
 sub=[r for r in rows[i*10:i*10+10] if r[19]]
 if not sub:continue
 img=cam.retrieve()[1][80:,:640]
 for r in sub:
    p=next(p for l,p in refs[i] if l==r[18])
    ref=norm(p,phase(i))
    a,b=skin(ref,r[19:21]),skin(img,r[9:11])
    u,v=edge(a),edge(b)
    diff=round(float((dist(u,v)+dist(v,u))/2),2) if u.any() and v.any() else ''
    out.append([*r[:5],*r[18:21],*r[9:11],r[21],round(np.count_nonzero(a&b)/max(1,np.count_nonzero(a|b)),3),np.count_nonzero(a),np.count_nonzero(b),diff])
with (dst/'tips.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows(out)
for name in dict.fromkeys(r[4] for r in out[1:]):
 t=[r for r in out[1:] if r[4]==name]
 print(name,len(t),np.median(np.array([[r[10],r[11]] for r in t],float),0),[(r[0],r[11]) for r in sorted(t,key=lambda r:r[11])[:3]])
