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
regions={39:[('左肘',171,304,232,367)],46:[('折れ目',174,307,225,357)],47:[('折れ目',174,307,225,357)],51:[('左肘',182,302,240,359)],130:[('親指',162,316,201,358),('袖口',195,331,238,389)],135:[('左手',130,309,206,400)],137:[('左手',114,311,200,401)],225:[('右前腕',338,388,426,510)],235:[('右前腕',330,397,415,508)],261:[('右前腕',351,381,438,521)],315:[('右上腕',351,265,412,386)]}
out=[['通しF','対象','原画','左','上','右','下','RGB前','RGB後','輪郭距離前','輪郭距離後']]
def edge(pic):
 return cv.Canny(cv.GaussianBlur(cv.cvtColor(pic,cv.COLOR_BGR2GRAY),(3,3),.65),40,90)
def dist(a,b):
 return cv.distanceTransform(255-b,cv.DIST_L2,5)[a>0].mean()
def errors(a,b):
 x,y=edge(a),edge(b)
 return cv.absdiff(a,b).mean(),(dist(x,y)+dist(y,x))/2
for i in range(316):
 for v in caps:assert v.grab()
 if i not in regions:continue
 images=[v.retrieve()[1][80:,:640]for v in caps]
 for label,x,y,X,Y in regions[i]:
    for l,p in refs[i]:
        a=norm(p,i)[y:Y,x:X]
        metrics=np.array([errors(a,k[y:Y,x:X])for k in images])
        out.append([i,label,l,x,y,X,Y,*metrics.T.flatten().round(3)])
with (d/'regions.csv').open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(out)