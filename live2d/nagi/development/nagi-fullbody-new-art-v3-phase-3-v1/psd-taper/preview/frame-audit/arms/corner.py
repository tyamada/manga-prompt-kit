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
rows=[['F','動作秒','原画F','外縁差前','外縁差後','原画最大折れ角','前版最大折れ角','今回最大折れ角']]
def trace(im):return boundary(im[330:381,130:245])
def corner(x):
 s=np.convolve(x,np.ones(5)/5,'valid')
 theta=np.degrees(np.arctan((s[7:]-s[:-7])/7))
 return np.nanmax(abs(theta[7:]-theta[:-7]))
for i in range(51):
 for cap in caps: assert cap.grab()
 if i<43:continue
 imgs=[trace(cap.retrieve()[1][80:,:640]) for cap in caps]
 j=min(refs,key=lambda k:abs(k-i))
 ref=trace(norm(refs[j][0][1],j))
 vals=[np.nanmean(abs(x-ref)) for x in imgs]+[corner(x)for x in [ref,*imgs]]
 rows.append([i,round((i-15)/30,3),j,*np.round(vals,2)])
with (d/'corner.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(rows)
