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
for c in caps:c.set(cv.CAP_PROP_POS_FRAMES,130)
ims=[skin(c.read()[1][80:,:640])[300:410,120:220] for c in caps]
import csv
with (d/'palm.csv').open('w',encoding='utf-8-sig',newline='')as f:
 out=csv.writer(f,lineterminator='\n')
 out.writerow(['原画','前版IoU','今回IoU'])
 for label,p in refs[130]:
    ref=skin(norm(p,130))[300:410,120:220]
    out.writerow([label,*[round(float(np.count_nonzero(im&ref)/np.count_nonzero(im|ref)),4)for im in ims]])
