from render import *
def span(a,b):
    a=np.ascontiguousarray(a);b=np.ascontiguousarray(b)
    w=np.empty((65536,2))
    n=lib.intervals(ptr(a),len(a),ptr(b),len(b),ptr(w),len(w))
    assert n>=0
    if not n:return (1e3,-1e3)
    return w[:n,0].min(),w[:n,1].max()
def frames_contact(r):
    x=np.ascontiguousarray(np.stack([sheet(a) for a in r]))
    b=np.ascontiguousarray(skin)
    index=np.zeros(len(x),np.int32)-1
    lib.scan(ptr(x),len(x),x.shape[1],ptr(b),len(b),ptr(index))
    return index
def fit(j,r):
    f=np.arange(N)
    keys=np.where(visible[:,j])[0]*180
    shift=np.zeros((N,3))
    for i in keys:
        m=view[i]
        lo,hi=span(sheet(r[i]@m.T),skin@m.T)
        if lo<1 and hi>-1:shift[i]=min([lo-2,hi+2],key=abs)*m[2]
    shift=periodic(keys,shift[keys],N)
    for it in range(80):
        x=r+shift[:,None,None]
        index=frames_contact(x)
        ids=np.where(index>=0)[0]
        if not len(ids):break
        near=np.abs((ids[:,None]-keys+720)%N-720).min(1)
        i=ids[near.argmax()]
        v=sheet(x[i])[index[i]].mean(0)
        direction=normalized(v)
        w=np.exp(-.5*((f-i+720)%N-720)**2/90**2)
        delta=w[:,None]*direction
        delta-=periodic(keys,transform(view[keys].transpose(0,2,1),transform(view[keys],delta[keys])*[1,1,0]),N)
        shift+=delta*min(35,5/max(.05,delta[i]@direction))
    return shift,len(ids)
if __name__=='__main__':
    q,L,h,p,t=load_scene()
    shifts=[]
    for j in range(21):
        s,n=fit(j,h[:,j])
        shifts.append(s)
        x=q[::2,j]+s[::2,None]
        d=x-np.roll(x,1,axis=0)
        print(names[j],n,round(norm(s).max(),2),round(norm(d).max(),3),round(norm(d-np.roll(d,1,axis=0)).max(),4),flush=True)
    np.save('shift.npy',np.stack(shifts,1))
