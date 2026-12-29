from candidate import *
from finish import load_scene as reference, bend as before
def load_scene():
    q,l,h,p,t=reference()
    data=np.load('curves.npz')
    assert data['ids'].tolist()==list(layers18)
    h[:,list(layers18)]=data['rows']
    # Refit the 225 degree cover to the new depth envelope.
    j=next(j for j,(k,n,_) in enumerate(extras) if n==18 and k==5)
    m=view[900]
    others=np.concatenate([sheet(row@m.T) for row in h[900]]+[V[F]@m.T])
    p[j]+=max(0,span(sheet(p[j]@m.T),others)[1]+1.25)*m[2]
    return q,l,h,p,t

active=[j for j in layers18 if j!=13]
weights=np.clip((np.arange(33)-10)/22,0,1)**2
def bend(h,g,M):
    if not g or h.ndim!=4:return before(h,g,M)
    r=before(h,g,M)
    r[active]=h[active]+weights[:,None,None]*M[1]*(1.4*g*g)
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
