from dress import *
from dress import load_scene as unrouted, bend as drape
from functools import lru_cache

@lru_cache(maxsize=1)
def shifts():
    return np.load("route.npz")["d"]

def load_scene():
    q,l,h,p,t=unrouted()
    d=shifts()
    h+=d[:,:,None,None]
    for j,(k,n,_) in enumerate(extras):
        p[j]+=d[k*180,n]
    return q,l,h,p,t

def bend(h,g,M):
    if not g or h.ndim!=4:return drape(h,g,M)
    i=round(np.arctan2(-M[0,2],M[0,0])*720/np.pi)%N
    offset=shifts()[i,:,None,None]
    r=drape(h-offset,g,M)+offset
    r[19]+=4.8*4*g*(1-g)*np.exp(-((i-519)/31)**4)*view[519,2]
    return r

def pose_at(h,panels,lr,i,g,m):
    original=h[i].copy()
    original[9]=lr
    rows=bend(original,g,m)
    rows[9]=lr
    rows[13,0]=original[13,0]
    tri=[sheet(row) for row in rows]
    if i%180==0:
        for (k,n,_),p in zip(extras,panels):
            if k*180==i:tri[n]=np.concatenate([tri[n],sheet(bend(p,g,m))])
    return tri
