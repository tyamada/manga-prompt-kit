from pathlib import Path
import csv,sys,cv2 as cv,numpy as np
from PIL import Image,ImageDraw,ImageFont
dst=Path(__file__).resolve().parent
sys.path.insert(0,str(dst.parents[4]/'nagi-fullbody-new-art-v3-tracking-v179/preview/continuity-audit'))
from audit import refs,idle,art,target,phase,starts,ends,jp
def norm(p,k):
 if p==idle or p.parent.name=='art' and p.parent.parent.name=='nagi-fullbody-new-art-v3':
    im=cv.imread(str(p),-1).astype(float)
    return np.uint8(np.rint(im[:,:,:3]*im[:,:,3:]/255+np.array([248,245,244])*(1-im[:,:,3:]/255)))
 return cv.warpAffine(art(p,k),np.float32([[16/15,0,-64/3],[0,16/15,0]]),(640,1024),borderValue=(248,245,244))

jobs=[(51,50,290,180),(54,45,230,180),(75,0,306,180),(78,10,350,180),(119,82,360,180),(128,106,280,180),(130,110,275,180),(137,90,275,180),(141,82,282,180),(214,206,420,225),(240,206,420,225),(263,206,420,225),(304,98,335,280),(415,140,350,280),(517,140,350,280)]
cam=cv.VideoCapture(str(dst.parents[1]/'psd.mp4'))
pics={}
for i in range(567):
 ok,img=cam.read()
 if any(abs(i-j)<3 for j,*_ in jobs):pics[i]=img[80:,:640]
def label(im,title):
 a=cv.copyMakeBorder(cv.resize(im,(220,220)),26,0,1,1,cv.BORDER_CONSTANT,value=(50,33,21))
 cv.putText(a,title,(7,19),0,.48,(253,245,237),1,cv.LINE_AA)
 return a
for start in range(0,len(jobs),5):
 board=[]
 for i,x,y,n in jobs[start:start+5]:
    def crop(im):return im[y:y+n,x:x+n]
    js=[j for j in refs if abs(i-j)<6 and any(Image.open(p).width not in (520,1145,1138) for _,p in refs[j])]
    j=min(js,key=lambda k:abs(k-i))
    p=next(p for l,p in refs[j] if Image.open(p).width not in (520,1145,1138))
    board.append(np.hstack([label(crop(norm(p,phase(j))),f'ART F{j}')]+[label(crop(pics[k]),f'F{k}  {(k-starts[phase(k)])/30:.3f}s') for k in range(i-1,i+2)]))
 cv.imwrite(str(dst/('detail%d.png'%(1+start//5))),np.vstack(board))
