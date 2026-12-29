from source8 import *
def normalized(x):
    return x/np.maximum(norm(x)[...,None],1e-12)
def fit(j):
    ix=np.where(visible[:,j])[0]
    a=R[ix]
    xy=uv[ix,j]
    reference=np.linalg.pinv(a[:,:2].reshape(-1,3))@xy.transpose(0,2,1).reshape(-1,9)
    zref=a[:,2]@reference
    projected=norm(np.diff(xy,axis=1))
    length=projected.max(0)*1.025
    sigma=2*((np.arange(256)[:,None]>>np.arange(8))&1)-1
    offsets=np.zeros((len(ix),256,9))
    offsets[:,:,1:]=np.cumsum(sigma[None]*np.sqrt(length**2-projected[:,None]**2),2)
    base=(zref[:,None]-offsets).mean(2)*.55+zref[:,0:1]*.45
    # Sample both depth hemispheres and all possible link signs.
    rim=1-(xy[...,0]/105)**2-(xy[...,1]/125)**2
    bound=np.where(rim>0,114*np.sqrt(rim.clip(0)),-1000)
    z=np.concatenate([offsets+side*np.maximum(base*side,(bound[:,None]-side*offsets).max(2))[...,None] for side in [1,-1]],1)
    options=xy[:,None]@a[:,None,:2]+z[...,None]*a[:,None,None,2]
    curvature=norm(np.diff(normalized(np.diff(options,axis=2)),axis=2))
    score=curvature.clip(0,2).sum(2)+((z-zref[:,None])**2).mean(2)/2500+(z[:,:,0]-zref[:,0:1])**2/1800
    if j==13:score+=np.maximum(norm(options[:,:,0]-[0,115,0])-72,0)**2
    rows=np.arange(len(ix))
    keep=rows[:,None],score.argsort(1)[:,:48]
    paths=options[keep];cost=score[keep]
    # Minimize peak displacement as well as bending, closing the turn.
    best=np.where(np.eye(48),cost[0],np.inf);parents=[]
    for i in range(1,len(ix)+1):
        h=i%len(ix)
        delta=norm(paths[i-1,:,None]-paths[h,None,:])/((ix[h]-ix[i-1])%8)
        weight=(delta.max(2)/61)**3+(delta.mean(2)/55)**2
        total=best[:,:,None]+weight
        parents.append(total.argmin(1))
        best=total.min(1)+(cost[h] if h else 0)
    start=best.diagonal().argmin()
    pick=[start]
    for back in parents[::-1]:pick.append(back[start,pick[-1]])
    return ix*90,paths[rows,pick[:0:-1]],length
def enforce(q,l):
    out=q.copy()
    out[...,1:,:]=q[...,:1,:]+np.cumsum(normalized(np.diff(q,axis=-2))*l[...,None],axis=-2)
    return out
def periodic(t,p,n=720):
    # Periodic minimum bending-energy interpolant using discrete Green functions.
    k=np.arange(n//2+1)
    kernel=np.fft.irfft(np.r_[0.,(np.sin(np.pi/n)/np.sin(k[1:]*np.pi/n))**4],n)
    mat=kernel[t[:,None]-t]+1
    return ((kernel[np.arange(n)[:,None]-t]+1)@np.linalg.solve(mat,p.reshape(len(t),-1))).reshape(n,*p.shape[1:])
def run():
    qs=[];ls=[]
    for j in range(21):
        t,p,l=fit(j)
        q=enforce(periodic(t,p),l)
        for radius in (24,18,12,9,6):
            gain=np.exp(-.5*(np.fft.rfftfreq(len(q))*2*np.pi*radius)**2)
            avg=np.fft.irfft(np.fft.rfft(q,axis=0)*gain[:,None,None],axis=0)
            q=enforce(avg+periodic(t,p-avg[t]),l)
        qs.append(q);ls.append(l)
    q=np.stack(qs,1)
    stats(q)
    np.savez_compressed('rotation.npz',q=q,L=ls)
def stats(q):
    print('err',np.nanmax(norm(transform(R[:,:2],q[::90])-uv)))
    for k in (1,2,3):
        dx=norm(np.diff(np.concatenate([q,q[:k]]),k,axis=0))
        i,j,b=np.unravel_index(dx.argmax(),dx.shape)
        print(k,dx.max(),i,names[j],b,'rms',np.sqrt((dx**2).mean()),np.round(dx.max((0,2)),3))
if __name__=='__main__':run()
