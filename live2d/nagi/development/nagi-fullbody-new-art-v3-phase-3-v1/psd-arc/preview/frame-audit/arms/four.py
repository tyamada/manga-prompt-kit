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
caps=[cv.VideoCapture(str(p/'preview/psd.mp4')) for p in [d.parents[3]/'psd-foreshorten',d.parents[2]]]
rows=[]
for i in range(325):
 for v in caps:assert v.grab()
 if i not in (51,130,132,135,256,324):continue
 ref=norm(refs[i][0][1],i)
 x,y=(65,268)if i==51 else (105,256)if i<198 else (286,341)if i==256 else (96,345)
 panels=[]
 for label,pic in zip(['ART','PREVIOUS','CURRENT'],[ref]+[v.retrieve()[1][80:,:640]for v in caps]):
    a=pic[y:y+219,x:x+225]
    a=cv.copyMakeBorder(a,28,0,0,3,cv.BORDER_CONSTANT,value=(50,32,22))
    cv.putText(a,f'{label}   F{i}',(10,20),0,.52,(255,255,255),1,cv.LINE_AA)
    panels.append(a)
 rows.append(np.hstack(panels))
assert cv.imwrite(str(d/'four.png'),np.vstack(rows))
