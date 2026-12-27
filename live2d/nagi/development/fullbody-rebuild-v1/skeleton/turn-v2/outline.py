from pathlib import Path
import sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'turn-v1'))
from measure import bpy,read,write,K,image,np
import itertools
B=D/'../../artwork/turn-v2'
views=read(B/'views.csv');coords=read(D/'projection.csv')
log=[['frame','id','angle','joint','outsidePx','source']]
assert len(views)==185 and len(coords)==185*len(K)
for i,v in enumerate(views):
 path=B/v['path']
 rgb=image(path);h,w=rgb.shape[:2]
 mask=(rgb[:,:,1]<.81)&(rgb[:,:,2]<.94)
 # Enclose light fabrics and skin between silhouette edges.
 inside=np.logical_and(np.maximum.accumulate(mask,1),np.maximum.accumulate(mask[:,::-1],1)[:,::-1])
 sc=float(v['scale'])
 for p in coords[i*len(K):(i+1)*len(K)]:
  assert (p['id'],p['frame'],p['angle'])==(v['id'],v['frame'],v['angle'])
  x=float(p['x'])*sc+float(v['cx']);y=float(p['y'])*sc+float(v['top'])
  k=p['joint']
  if k=='floor' or (v['id'] not in ('N0278','N0191','N0192') and (y>=h or float(p['y'])>325)):continue
  ix,iy=round(x),round(y)
  error=0.
  if not(0<=ix<w and 0<=iy<h and inside[iy,ix]):
   for radius in (int(sc*25)+3,int(sc*115)+3,max(h,w)*2):
    a=max(0,ix-radius);b=max(0,iy-radius)
    yy,xx=np.where(inside[b:max(0,iy+radius+1),a:max(0,ix+radius+1)])
    if len(xx):
     e=np.min(np.hypot(xx+a-x,yy+b-y))
     if e<radius: error=e/sc;break
   else:raise ValueError(v)
  log.append([v['frame'],v['id'],v['angle'],k,round(error,2),p['method'] or 'projection'])
write(D/'outline.csv',log)
