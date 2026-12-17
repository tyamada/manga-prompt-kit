from pathlib import Path
import re,csv,json,sys,subprocess,base64
import cv2 as cv
import numpy as np
out=Path(__file__).resolve().parent
art=out.parents[1]/'nagi-fullbody-new-art-v3-bow-midpoints-v1'
clip=out.parent/'preview/bow-v173.mp4'
def mask(im):
    if im.shape[2]==4:return im[:,:,3]>127
    return (np.min(im[:,:,:3],axis=2)<212) | (np.ptp(im[:,:,:3],axis=2)>18)

def measure(im,video=False):
    m=mask(im)
    h,w=im.shape[:2]
    s=960/h if h!=1768 else 920/1723
    dx=320-w*s/2
    dy=0
    X=np.clip(((np.arange(640)+.5-dx)/s).astype(int),0,w-1)
    Y=np.clip(((np.arange(960)+.5)/s).astype(int),0,h-1)
    idx=np.ix_(Y,X)
    silhouette=m[idx]
    b,g,r=im[idx][:,:,:3].astype('int16').transpose(2,0,1)
    hand=(r-g>15)&(r-b>22)&(r>155)&silhouette
    _,labels,stats,centres=cv.connectedComponentsWithStats(hand.astype('uint8'))
    xy=[]
    for side in [False,True]:
        candidates=[i for i,(x,y,bw,bh,area) in enumerate(stats) if 410<y<514 and (x>=320)==side and area>150 ]
        assert candidates,stats[stats[:,4]>150]
        k=max(candidates,key=lambda i:stats[i,4])
        Y0,X0=np.where(labels[:stats[k,1]+40]==k)
        xy.extend([round(float(X0.mean()),2),round(float(Y0.mean()),2)])
    edge=np.median(639-np.argmax(silhouette[245:300,::-1],axis=1))
    return dict(x=xy[0],y=xy[1],u=xy[2],v=xy[3],top=int(np.where(silhouette)[0].min()),shoulder=float(edge),geo=[dx,dy,s*w,s*h],shape=silhouette)


old=out.parents[1]/'nagi-fullbody-new-art-v3-tracking-v172/preview/bow-audit'
def read(name):
    return list(csv.reader((old/name).read_text(encoding='utf-8-sig').splitlines()))[1:]
prior=read('trajectory.csv')
artrows=read('frames.csv')
refs={}
for line in (art/'README.md').read_text(encoding='utf8').splitlines():
    if not re.match(r'^\| \d',line):continue
    n=int(line.split('|')[2])
    refs[n]=[]
    for name,p in re.findall(r'\[([^]]+)\]\(([^)]+)\)',line):
        info=measure(cv.imread(str(art/p),-1))
        refs[n].append(dict(info,path=p,name=name))
cap=cv.VideoCapture(str(clip))
assert cap.get(cv.CAP_PROP_FPS)==30
frames=[]
while True:
    ok,im=cap.read()
    if not ok:break
    frames.append(measure(im,True))
assert len(frames)==81
import itertools
with (clip.parent/'comparison.csv').open('w',encoding='utf-8-sig',newline='') as stream:
    w=csv.writer(stream,lineterminator='\n')
    w.writerow(['F','秒','基準','肩髪172','肩髪173','左移動172','左移動173','右移動172','右移動173','左差172','左差173','右差172','右差173'])
    for n in range(1,81):
        r=prior[n]
        lo=max(k for k in refs if k<=n)
        hi=min(k for k in refs if k>=n)
        t=0 if hi==lo else (n-lo)/(hi-lo)
        def vec(f):
            return np.array([f[k] for k in 'xyuv']).reshape(2,2)
        def dist(a,b):
            return np.linalg.norm(a-b,axis=1).round(1)
        pos=vec(frames[n])
        prev=np.array(r[5:9],float).reshape(2,2)
        step=dist(pos,vec(frames[n-1]))
        pairs=[(a,a) for a in refs[n]] if n in refs else itertools.product(refs[lo],refs[hi])
        for l,h in pairs:
            name=l['name'] if lo==hi else l['name']+'→'+h['name']
            target=(1-t)*vec(l)+t*vec(h)
            oldgap=dist(prev,target)
            gap=dist(pos,target)
            row=[n,r[1],name,r[4],frames[n]['shoulder'],r[9],step[0],r[10],step[1],oldgap[0],gap[0],oldgap[1],gap[1]]
            w.writerow(row)
            if 4<=n<=11 or 48<=n<=52 or 62<=n<=67:print(*row)
