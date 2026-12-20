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
# Compare the moving sleeve against both references. The outline is the
# leftmost run of non-background pixels on each row through the elbow.
def boundary(pic):
    foreground=(np.linalg.norm(pic.astype(float)-[248,245,244],axis=2)>26).astype(np.uint8)
    mask=cv.morphologyEx(foreground,cv.MORPH_OPEN,np.ones((3,3),np.uint8))
    return np.where(mask.any(1),np.argmax(mask,axis=1),np.nan)
def tile(a,label):
    p=cv.resize(a,(232,280),interpolation=cv.INTER_CUBIC)
    p=cv.copyMakeBorder(p,27,0,0,3,cv.BORDER_CONSTANT,value=(50,32,22))
    cv.putText(p,label,(8,19),0,.48,(255,255,255),1,cv.LINE_AA)
    return p
board=[]
rows=[['F','秒','原画F','原画','左外縁の平均距離前','左外縁の平均距離後','肘内側の明度差前','肘内側の明度差後','直前からの外縁変化前','直前からの外縁変化後']]
def crop(p):return p[267:407,147:263]
def light(p):return cv.cvtColor(p[56:86,44:64],cv.COLOR_BGR2GRAY).astype(float)
for i in range(43):
    for v in caps:assert v.grab()
    if i<35:continue
    pics=[crop(v.retrieve()[1][80:,:640])for v in caps]
    outlines=np.array([boundary(t)[38:102]for t in pics])
    if i>35:
        step=np.nanmean(abs(outlines-last),axis=1)
        js=[i]if i in refs else [max(j for j in refs if j<i),min(j for j in refs if j>i)]
        for j in js:
            for label,p in refs[j]:
                a=crop(norm(p,j))
                diffs=np.nanmean(abs(outlines-boundary(a)[38:102]),axis=1)
                levels=[abs(light(pic)-light(a)).mean()for pic in pics]
                rows.append([i,round((i-15)/30,3),j,label,*np.round([*diffs,*levels,*step],3)])
        left,right=[crop(norm(refs[j][0][1],j))for j in (js[0],js[-1])]
        board.append(np.hstack([tile(pic,l)for pic,l in zip([left,*pics,right],[f'ART F{js[0]}',f'PREVIOUS F{i}',f'CURRENT F{i}',f'ART F{js[-1]}'])]))
    last=outlines
assert cv.imwrite(str(d/'elbow.png'),np.vstack(board))
with (d/'elbow.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(rows)