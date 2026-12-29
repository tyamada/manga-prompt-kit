from measure import *
N=48
stride=N//8
aim=np.deg2rad(np.array([-28,-15,0,20,36,-46,-33,46,33,-68,-52,68,52,264,240,216,192,168,144,120,96]))[:,None]
def init():
    y=np.where(visible[...,None],uv[...,1],np.nanmedian(uv[...,1],0))
    u=arc(y)
    for j in range(1,9):u[...,j]=np.minimum(u[...,j],u[...,j-1]-10)
    phi=np.arange(8)[:,None,None]*np.pi/4
    ray=np.arcsin(np.clip(np.nan_to_num(uv[...,0])/(radius*np.cos(np.maximum(u,0)/height)),-1,1))
    # Compare two inverse directions per projection and search complete cycles.
    bits=(np.arange(256)[:,None,None,None]>>np.arange(8)[:,None,None])&1
    paths=np.where(bits,ray,np.pi-ray)+phi-aim
    paths=np.arctan2(np.sin(paths),np.cos(paths))
    for _ in range(5):paths=np.where(visible[...,None],paths,.45*(np.roll(paths,1,1)+np.roll(paths,-1,1)))
    energy=(paths**2+.6*(np.roll(paths,1,1)-paths)**2+.75*(np.roll(paths,1,1)+np.roll(paths,-1,1)-2*paths)**2).sum((1,3))
    a=paths[energy.argmin(0),:,np.arange(21)].transpose(1,0,2)+aim
    a[...,0]=.42*a[...,0]+.58*aim[:,0]
    return sample(np.stack([u,a*140],-1),np.arange(N)*360/N)
def fixed(x):
    for i,j,k in [(6,13,0),(7,18,7)]:
        X,Y=uv[i,j,k]
        s=arc(np.full((21,1),Y))[j,0]
        t=np.arcsin(X/(radius[j,0]*np.cos(max(0,s)/height[j,0])))
        roots=np.array([t,np.pi-t])+i*np.pi/4
        d=roots-aim[j,0]
        d=np.arctan2(np.sin(d),np.cos(d))
        x[i*stride,j,k]=[s,140*(aim[j,0]+d[np.argmin(abs(d))])]
def jac(u,a,g):
    lat=np.maximum(0,u)/height
    sn,cs=np.sin(a),np.cos(a)
    du=g[...,1]*np.cos(lat)-radius/height*np.sin(lat)*(g[...,0]*sn+g[...,2]*cs)
    da=radius/140*np.cos(lat)*(g[...,0]*cs-g[...,2]*sn)
    return np.stack([du,da],-1)
def solve():
    x=init();fixed(x)
    target=np.nan_to_num(uv)
    wt=visible[...,None,None]*np.full((9,1),5.)
    wt[3:6]*=1.32
    wt[:,15:17]*=1.35
    wt[2,15:17]*=2
    wt[:,15:17,8]*=1.45
    wt[7,18]=190;wt[6,13]=50
    v=w=0
    for i in range(1400):
        u=x[...,0];a=x[...,1]/140
        q=space(u,a)
        d=np.diff(q,axis=2);l=norm(d)
        scale=1+16*min(1,i/650)**2
        err=(l-l.mean(0))
        grad=1.4*err+scale*(l.sum(-1,keepdims=True)-l.sum(-1,keepdims=True).mean(0))
        grad+=5*(np.minimum(0,err+7)+np.maximum(0,err-7))
        z=d*(grad/l)[...,None]
        g=np.zeros_like(q);g[:,:,1:]+=z;g[:,:,:-1]-=z
        bend=np.diff(q,2,axis=2)*.055
        g[:,:,:-2]+=bend;g[:,:,1:-1]-=2*bend;g[:,:,2:]+=bend
        dd=np.roll(q,1,0)+np.roll(q,-1,0)-2*q
        smooth=dd*(3.8+.080*np.sum(dd**2,axis=-1,keepdims=True))
        vel=np.roll(q,-1,0)-q
        peak=vel*(.05+.00017*np.sum(vel**2,axis=-1,keepdims=True)+.00000019*np.sum(vel**2,axis=-1,keepdims=True)**2)
        g+=np.roll(smooth,1,0)+np.roll(smooth,-1,0)-2*smooth+np.roll(peak,1,0)-peak
        delta=transform(R[:,:2],q[::stride])-target
        g[::stride]+=transform(R[:,:2].transpose(0,2,1),wt*delta*(1+5/np.hypot(4,norm(delta))[...,None]))
        g[:,:,0]+=.4*(q[:,:,0]-q[:,:,0].mean(0))
        J=jac(u,a,g)
        slack=np.maximum(0,8+np.diff(u,axis=2))*60
        J[:,:,1:,0]+=slack;J[:,:,:-1,0]-=slack
        J[...,0]+=60*np.maximum(0,u-height*np.pi/2+6)
        J[6*stride,13,0]=0;J[7*stride,18,7]=0
        v=.91*v+.09*J;w=.99*w+.01*J**2
        x-=1.04*min(1,(1400-i)/150)*v/(np.sqrt(w)+1e-7)
    return x
if __name__=='__main__':
    x=solve()
    np.savez_compressed('keys.npz',keys=x,ids=names,radius=radius,height=height)
    t=sample(x,np.arange(721)*.5)
    q=space(t[...,0],t[...,1]/140)
    e=norm(transform(R[:,:2],q[:-1:90])-uv)
    l=norm(np.diff(q,axis=2)).sum(2)
    print('err',np.nanmean(e),np.nanmax(e),e[6,13],e[7,18])
    print('length',np.round(l.max(0)/l.min(0),3))
    print('motion',norm(np.diff(q,axis=0)).max(),norm(np.diff(q,2,axis=0)).max(),np.diff(t[...,0],axis=2).max(),np.max(t[...,0]-height*np.pi/2))
