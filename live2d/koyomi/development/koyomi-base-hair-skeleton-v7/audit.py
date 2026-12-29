from motion import *
def mids(a):return (a[1:]+a[:-1])*.5
def compute(k,y,p,r,l,v):
    x,cloth,pre,post,theta=process(k,y,p,r,l,v)
    full=np.empty((1441,21,9,3));full[::2]=x
    full[1::2]=pose(mids(x),L)
    m=rot(mids(y),mids(p))
    c=[np.concatenate([triangles(g) for g in clothes((i+.5)/120,*vals)]).copy() for i,vals in enumerate(zip(mids(r),mids(l),mids(v)))]
    f=check(transform(m,full[1::2]),c)
    b=bridge(full[:,13,0])
    print(k,'gap',head(full).min(),'roof',post.max(),f.max(),'bridge',norm(closest(b/scalp)[0]).min(0),'range',norm(full[:,13,0]-anchor).min(),norm(full[:,13,0]-anchor).max(),'angle',np.max(norm(np.diff(b,axis=0))),flush=True)
    np.savez_compressed(k+'.npz',nodes=x,pre=pre,post=post,mid=f,theta=theta)
if __name__=='__main__':
    for k,*args in tests():compute(k,*args)
