from pathlib import Path
import cv2 as cv,numpy as np,sys
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parents[4]/'nagi-fullbody-new-art-v3-tracking-v179/preview/continuity-audit'))
from audit import refs,phase,art
pics=[cv.warpAffine(art(p,phase(263)),np.float32([[16/15,0,-64/3],[0,16/15,0]]),(640,1024))for _,p in refs[263]]
for r in [d.parents[3]/'psd-sleeve-depth',d.parents[2]]:
 v=cv.VideoCapture(str(r/'preview/psd.mp4'))
 v.set(cv.CAP_PROP_POS_FRAMES,263)
 pics.append(v.read()[1][80:,:640])
tiles=[]
for im in pics:
 b,g,r=im[500:577,388:454].astype('int16').transpose(2,0,1)
 mask=np.uint8((r>139)&(r-g>13)&(r-b>17))
 pts=np.column_stack(np.where(mask)[::-1])+[388,500]
 tip=pts[pts[:,1]>pts[:,1].max()-3].mean(0)
 print(tip)
 tile=im[490:600,340:472].copy()
 cv.circle(tile,tuple(np.rint(tip-[340,490]).astype(int)),3,(45,220,72),1)
 tiles.append(tile)
cv.circle(tiles[-1],(33,86),3,(30,30,255),1)
cv.imwrite(str(d/'hand263.png'),cv.resize(np.hstack(tiles),None,fx=2,fy=2))
