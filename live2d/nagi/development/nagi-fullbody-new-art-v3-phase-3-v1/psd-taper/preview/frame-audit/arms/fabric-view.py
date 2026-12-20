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
with (d/'fabric.csv').open(encoding='utf-8-sig')as f: rows=list(csv.reader(f))[1:]
samples=sorted((r for r in rows if float(r[4])>=20),key=lambda r:-float(r[-1]))[:6]
with (d/'arms.csv').open(encoding='utf-8-sig')as f:arm=list(csv.reader(f))[1:]
pics=[]
for r in samples:
 i=int(r[0])
 loc=next(x for x in arm if x[0]==r[0] and x[6]==r[3] and x[7]=='前腕' and x[3]=='指定' and x[10])
 x,y=np.rint((np.array(loc[9:11],float)+np.array(loc[11:13],float))/2).astype(int)-82
 tiles=[]
 for cap in caps:
    cap.set(cv.CAP_PROP_POS_FRAMES,i)
    tiles.append(cap.read()[1][80:,:640])
 ref=norm(refs[i][0][1],i)
 line=np.hstack([im[y:y+164,x:x+164] for im in [ref]+tiles])
 line=cv.copyMakeBorder(line,27,0,0,2,cv.BORDER_CONSTANT,value=(50,32,22))
 cv.putText(line,f'ART  F{i}                   PREVIOUS               CURRENT',(5,18),0,.45,(255,255,255),1,cv.LINE_AA)
 pics.append(line)
assert cv.imwrite(str(d/'fabric.png'),np.vstack([np.hstack(pics[j:j+2])for j in range(0,6,2)]))
