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
# Same crop on both videos. Keep the two adjacent references when between keys.
window=range(133,141)
out=[['F','動作秒','原画F','原画','肌領域IoU前','肌領域IoU後','輪郭距離前','輪郭距離後','直前からの肌領域変化前','直前からの肌領域変化後']]
def crop(pic):return pic[308:406,98:211].copy()
def skin(pic):
    b,g,r=pic.astype(np.int16).transpose(2,0,1)
    return np.uint8((r>139)&(r-g>13)&(r-b>17))*255
def edge(mask):return cv.morphologyEx(mask,cv.MORPH_GRADIENT,np.ones((3,3),np.uint8))
def dist(a,b):return cv.distanceTransform(255-b,cv.DIST_L2,5)[a>0].mean()
def overlap(a,b):return np.count_nonzero(a&b)/np.count_nonzero(a|b)
def stats(a,b):
    x,y=edge(a),edge(b)
    return overlap(a,b),(dist(x,y)+dist(y,x))/2
def labelled(pic,label):
    p=cv.resize(pic,(226,196),interpolation=cv.INTER_CUBIC)
    p=cv.copyMakeBorder(p,25,0,0,3,cv.BORDER_CONSTANT,value=(50,32,22))
    cv.putText(p,label,(9,18),0,.5,(255,255,255),1,cv.LINE_AA)
    return p
import csv
board=[]
for i in range(141):
    for v in caps:assert v.grab()
    if i not in window:continue
    pair=[crop(v.retrieve()[1][80:,:640])for v in caps]
    masks=list(map(skin,pair))
    if i==133:past=masks;continue
    step=[1-overlap(a,b)for a,b in zip(past,masks)]
    past=masks
    js=[i] if i in refs else [max(j for j in refs if j<i),min(j for j in refs if j>i)]
    for j in js:
        for label,p in refs[j]:
            a=skin(crop(norm(p,j)))
            out.append([i,round((i-105)/30,3),j,label,*np.array([stats(a,b) for b in masks]).T.flatten().round(4),*np.round(step,4)])
    left,right=[crop(norm(refs[j][0][1],j))for j in (js[0],js[-1])]
    board.append(np.hstack([labelled(a,l) for a,l in zip([left,*pair,right],[f'ART F{js[0]}',f'PREVIOUS F{i}',f'CURRENT F{i}',f'ART F{js[-1]}'])]))
assert cv.imwrite(str(d/'fingers.png'),np.vstack(board))
with (d/'fingers.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(out)