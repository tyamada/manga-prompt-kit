from pathlib import Path
import numpy as np,csv,collections
d=Path(__file__).resolve().parent
def read(p):
 with (d/p).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
def write(p,rows):
 with (d/p).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows(rows)
a=read('arms.csv')
f=read('digits.csv')
m=read('../' * 3+'../psd-arm-fold/preview/frame-audit/arms/ray-fit/motion.csv')
import cv2 as cv
from collections import Counter
print(Counter(r[3] for r in {r[0]:r for r in a}.values()))
b=read('both.csv')
h=[['F','動作','秒','種別','原画F','原画','画面側','部位','推定Z差','傾斜度','手前側','原画近−遠','動画近−遠','幅変化誤差','原画膨らみ','動画膨らみ','膨らみ誤差','短縮注意']]
for r in b:
 i=int(r[0]);side='左右'.index(r[6]);j=['上腕','前腕'].index(r[7])
 k=i*10+side*5+j
 z=float(m[k+1][8])-float(m[k][8]);tilt=float(m[k+1][12])
 def trend(o):return round((float(r[o+2])-float(r[o]))*np.sign(z),2)
 x=trend(8) if r[8] else None;y=trend(12)
 h.append(r[:8]+[round(z,2),round(tilt,2),(['肩','肘','手首'][j+int(z>0)] if abs(tilt)>=10 else '僅差'),x,y,abs(y-x) if x!=None else '',r[11],r[15],abs(float(r[15])-float(r[11])) if r[11] else '',int(abs(tilt)>65)])
write('depth.csv',h)
for i in [39,51,54,119,128,130,141,240,263,304,517]:
 for r in h[1:]:
    if int(r[0])==i and r[6]=='左' and r[11]!=None and r[7]=='前腕':print(i,r[5],r[9:16])
for p in ['上腕','前腕']:
 t=[r for r in h[1:] if r[3]=='指定' and r[7]==p and r[11]!=None and 30<=abs(r[9])<=65]
 print(p,len(t),np.median([[r[13],r[16]] for r in t],axis=0),sum(r[11]*r[12]<0 for r in t))
# Decoded hand silhouettes and frame-to-frame changes.
aidx={}
for n in range(0,len(a),3):aidx[int(a[n][0]),'左右'.index(a[n][6])]=a[n:n+3]
cam=cv.VideoCapture(str(d.parents[1]/'psd.mp4'))
tr=[['F','動作','秒','画面側','肩移動','肘移動','手首移動','指先代表移動','肌重心移動','手の面積','位置補正後の肌IoU','画面内の肌IoU','腕周辺RGB変化','前から絵変更','最大指移動','最大指二階差','手の推定傾斜']]
last={}
for i in range(567):
 ok,img=cam.read();assert ok
 img=img[80:,:640]
 for s in range(2):
    t=aidx[i,s]
    q=np.array([t[0][16:18],t[0][18:20],t[1][18:20],t[2][18:20]],float)
    X,Y=q[2]
    B,G,R=img.astype('int16').transpose(2,0,1)
    y,x=np.ogrid[:1024,:640]
    mask=np.uint8((R>139)&(R-G>13)&(R-B>17)&((x-X)**2+(y-Y)**2<110**2)&(y<605)&(y>173)&((x<320) if s==0 else (x>=320)))
    if 198<=i<=278:
        # Suppress exposed thighs below the skirt using a neighbourhood of the finger axes.
        region=np.zeros_like(mask)
        for z in f[i*10+s*5:i*10+s*5+5]:
            if z[7]:
                root,tip=np.rint(np.array(z[7:11],float).reshape(2,2)).astype(int)
                cv.line(region,tuple(root),tuple(tip),1,24)
        mask[558:,222:419]&=region[558:,222:419]
    _,labels,stats,cent=cv.connectedComponentsWithStats(mask)
    ids=[k for k in range(1,len(stats)) if stats[k,4]>90]
    if not ids:print('missing',i,s);continue
    k=min(ids,key=lambda k:np.linalg.norm(cent[k]-q[2]))
    mask=labels==k
    c=cent[k]
    pq,pc,pm,pi=last.get(s,(q,c,mask,img))
    shift=np.rint(c-pc).astype(int)
    def iou(m):return (mask&m).sum()/(mask|m).sum()
    reg=cv.absdiff(img,pi)[200:605,s*320:s*320+320]
    sub=f[i*10+s*5:i*10+s*5+5]
    def peak(j):return max([float(r[j]) for r in sub if r[j]] or [0])
    tr.append([i,*t[0][1:3],'左右'[s],*np.linalg.norm(q-pq,axis=1).round(2),round(np.linalg.norm(c-pc),2),mask.sum(),round(iou(np.roll(pm,shift[::-1],(0,1))),3),round(iou(pm),3),round(reg.mean(),3),peak(23),peak(14),peak(16),m[i*10+s*5+3][12]])
    last[s]=q,c,mask,img
write('steps.csv',tr)
for motion in dict.fromkeys(r[1] for r in tr[1:]):
 t=[r for r in tr[1:] if r[1]==motion]
 print(motion,[(r[0],r[3],r[10]) for r in sorted(t,key=lambda r:r[10])[:4]],[(r[0],r[8]) for r in sorted(t,key=lambda r:-r[8])[:2]])
