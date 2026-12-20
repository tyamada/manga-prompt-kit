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
from roundness import new, rows as info
out=[]
for i in range(316):
 for v in caps:assert v.grab()
 if i not in (39,130,137,225,315):continue
 k=int(i>=198)
 cuff=new[k][i].reshape(5,5,2)[3]
 sleeve=new[k+2][i].reshape(18,9,2)[15,1:8]
 center=np.rint(cuff.mean(0)).astype(int)
 print(i,center)
 x,y=center-[76,78]
 pics=[norm(refs[i][0][1],i)]+[v.retrieve()[1][80:,:640] for v in caps]
 panels=[]
 for label,pic in zip(['ART','PREVIOUS','CURRENT','ARC %.1f deg'%info[1+2*i+k][5]],pics+pics[-1:]):
    a=cv.resize(pic[y:y+156,x:x+152],(304,312),interpolation=cv.INTER_CUBIC)
    if label.startswith('ARC'):
        for points,color in [(sleeve,(50,120,240)),(cuff,(70,165,0))]:
            pts=np.int32(np.rint((points-[x,y])*2+.5))
            cv.line(a,pts[0],pts[-1],(80,55,40),1,cv.LINE_AA)
            cv.polylines(a,[pts],False,color,2,cv.LINE_AA)
    a=cv.copyMakeBorder(a,30,0,0,3,cv.BORDER_CONSTANT,value=(50,32,22))
    cv.putText(a,f'{label}   F{i}',(10,21),0,.56,(255,255,255),1,cv.LINE_AA)
    panels.append(a)
 out.append(np.hstack(panels))
assert cv.imwrite(str(d/'roundness.png'),np.vstack(out))
