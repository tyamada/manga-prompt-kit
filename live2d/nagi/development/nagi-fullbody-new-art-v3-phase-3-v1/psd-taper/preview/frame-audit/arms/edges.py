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
out=[]
for i in range(325):
 for c in caps:assert c.grab()
 if i not in (39,46,47,130,225,324):continue
 pics=[norm(refs[i][0][1],i)]+[c.retrieve()[1][80:,:640] for c in caps]
 x,y={39:(201,359),46:(202,355),47:(202,355),130:(194,358),225:(382,452),324:(391,307)}[i]
 parts=[p[y-74:y+74,x-72:x+72].copy()for p in pics]
 ref,old,new=[cv.Canny(cv.GaussianBlur(a,(3,3),.7),35,80) for a in parts]
 stack=[]
 for label,pic in zip([f'ART  F{i}','PREVIOUS','CURRENT','EDGES'],parts+[np.full_like(parts[0],(44,32,27))]):
    if label=='EDGES':
        pic[ref>0]=(60,161,255)
        pic[new>0]=(255,235,78)
        pic[(new>0)&(ref>0)]=255
    tile=cv.resize(pic,(288,296),interpolation=cv.INTER_CUBIC)
    tile=cv.copyMakeBorder(tile,30,0,0,2,cv.BORDER_CONSTANT,value=(44,32,27))
    cv.putText(tile,label,(12,21),0,.58,(255,255,255),1,cv.LINE_AA)
    stack.append(tile)
 out.append(np.hstack(stack))
assert cv.imwrite(str(d/'edges.png'),np.vstack(out))
