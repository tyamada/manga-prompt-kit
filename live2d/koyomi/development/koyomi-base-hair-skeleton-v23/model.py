from motion import *
tab=np.load('cloth.npy')
def model(g):
    q,L,h,p=fresh()
    m=rot(yaw,pitch*g)
    a,r=posed(q,h,g,m,angles20(g,tab))
    short_swing(a,r,g)
    a,r=solve_motion(q,a,r,L,m,g)
    return a,L,r,attach(q,r,p,angles20(g,tab),g),m
def separate(groups):
    a=np.ascontiguousarray(np.concatenate(groups))
    off=np.cumsum([0]+[len(b) for b in groups],dtype=np.int32)
    ends=np.zeros(22,np.int32);ratio=np.zeros(21)
    out=np.empty((80000,3,3))
    n=lib.part(ptr(a),ptr(off),ptr(out),len(out),ptr(ends),ptr(ratio))
    assert n>0
    return [out[x:y] for x,y in zip(ends,ends[1:])],ratio
def cap_mask():
    # Shared triangles form the close-cropped underlayer over the occiput and temples.
    x,y,z=skin.mean(1).T
    return (z<np.abs(x))|(y>79)
def bundles(rows,i,m,p):
    raw=[[sheet(r)] for r in rows]
    for j,b in p[i]:raw[j].append(sheet(b))
    for j,b in enumerate(sockets(rows,m)):raw[j].append(sheet(b))
    return separate([np.concatenate(x) for x in raw])

def painted(rows,i,m,p):
    pieces,ratio=bundles(rows,i,m,p)
    ends=np.zeros(22,np.int32)
    fill=np.empty((80000,3,3))
    n=lib.coverage(ptr(fill),len(fill),ptr(ends))
    assert n>=0 and n==ends[-1]
    return [np.concatenate([a,fill[l:r]]) for a,l,r in zip(pieces,ends,ends[1:])],ratio
