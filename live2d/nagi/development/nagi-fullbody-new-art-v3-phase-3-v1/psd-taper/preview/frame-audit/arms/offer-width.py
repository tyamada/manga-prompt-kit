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
caps=[cv.VideoCapture(str(p/'preview/psd.mp4')) for p in [d.parents[3]/'psd-sleeve-depth',d.parents[2]]]
import csv
for v in caps:v.set(cv.CAP_PROP_POS_FRAMES,130)
pics=[norm(p,130)for _,p in refs[130]]+[v.read()[1][80:,:640]for v in caps]
rows=[['X','説明02','v156','前版','今回']]
for x in range(216,222):
 line=[x]
 for pic in pics:
    g=cv.cvtColor(pic,cv.COLOR_BGR2GRAY)[:,x]
    cloth=cv.morphologyEx(np.uint8((g>=103)&(pic[:,x,0].astype(float)-pic[:,x,1]>6)),cv.MORPH_CLOSE,np.ones((5,1),np.uint8)).ravel()>0
    a=np.where(~cloth[303:358])[0]
    b=np.where(~cloth[358:416])[0]
    line.append(int(358+b.min()-(303+a.max())-1)if len(a) and len(b)else '')
 rows.append(line)
print(rows)
with (d/'offer-width.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(rows)
print(np.nanmedian([[float(n) if n!='' else np.nan for n in r[1:]]for r in rows[1:]],axis=0))
