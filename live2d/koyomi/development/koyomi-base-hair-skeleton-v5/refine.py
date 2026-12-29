from source import *
def optimise(h,a):
    n=32
    basis=periodic(np.eye(8),np.arange(n)*360/n)
    def up(m,x):return (m@x.reshape(len(x),-1)).reshape(len(m),21,9)
    for j in range(5,21):
        delta=np.deg2rad(np.arange(-46,47))[:,None]
        theta=a[0,j,0]+delta
        e=np.hypot(section(h)[0,j,0]*np.sin(theta-np.deg2rad(np.arange(8)*45))-uv[:,j,0,0],h[0,j,0]-uv[:,j,0,1])
        loss=np.nanmean(e,1)+np.nanmax(e,1)*1.35+np.abs(delta[:,0])*5
        if j==18:loss+=1.2*e[:,7]
        a[:,j,0]=theta[loss.argmin(),0]
    x0=xyz(h,a)
    length=np.median(norm(np.diff(x0,axis=2)),0)
    v=0;w=0;param=np.stack([h,a*125])
    weight=visible[...,None,None]*1.
    weight[:,18]=4;weight[7,18]=350
    target=np.nan_to_num(uv)
    for i in range(360):
        yy=up(basis,param[0]);aa=up(basis,param[1])/125
        q=xyz(yy,aa)
        d=np.diff(q,axis=2);l=norm(d)
        e=(l-length)*1.4+np.minimum(0,l-.82*length)*4
        e+=np.maximum(0,l-1.18*length)*4
        e+=.38*(l-length).sum(2,keepdims=True)
        deriv=(e/l)[...,None]*d
        g=np.zeros_like(q)
        g[:,:,:-1]-=deriv;g[:,:,1:]+=deriv
        # Fairness in space and time on interpolated coordinates.
        curv=np.diff(q,2,axis=2)*.11
        g[:,:,:-2]+=curv;g[:,:,1:-1]-=2*curv;g[:,:,2:]+=curv
        t=np.roll(q,-1,0)+np.roll(q,1,0)-2*q
        g+=.73*(np.roll(t,-1,0)+np.roll(t,1,0)-2*t)
        g-=.028*t
        g[::4]+=4*transform(R[:,:2].transpose(0,2,1),weight*(transform(R[:,:2],q[::4])-target))
        dh=g[...,1]-np.maximum(0,yy)*radius**2/(height*section(yy))**2*(g[...,0]*q[...,0]+g[...,2]*q[...,2])
        da=(g[...,0]*q[...,2]-g[...,2]*q[...,0])/125
        grad=np.stack([up(basis.T,dh),up(basis.T,da)])
        grad[:,:,:,0]=0
        v=.9*v+.1*grad;w=.99*w+.01*grad**2
        param-=.82*min(1,(360-i)/80)*v/(np.sqrt(w)+1e-7)
        for j in range(1,9):param[0,:,:,j]=np.minimum(param[0,:,:,j],param[0,:,:,j-1]-4)
    # Pin the specifically marked B6 station by choosing its nearer cylindrical ray solution.
    a=param[1]/125
    ray=np.arcsin(uv[7,18,7,0]/radius[18,0])
    roots=np.array([ray,np.pi-ray])+np.deg2rad(315)
    delta=roots-a[7,18,7]
    delta=np.arctan2(np.sin(delta),np.cos(delta))
    a[7,18,7]+=delta[np.argmin(abs(delta))]
    param[0,7,18,7]=uv[7,18,7,1]
    return param[0],a
if __name__=='__main__':
    h,a,w=fit();h,a=optimise(h,a)
    g=xyz(h,a)
    e=norm(transform(R[:,:2],g)-uv)
    print(np.nanmean(e),np.nanmax(e),e[7,18])
    y=np.arange(721)*.5
    hh=periodic(h,y);aa=periodic(a,y)
    u=xyz(hh,aa)
    l=norm(np.diff(u,axis=2))
    print(np.diff(hh,axis=2).max(),np.max(hh-height),norm(np.diff(u,axis=0)).max(),norm(np.diff(u,2,axis=0)).max(),(l.max(0)/l.min(0)).max(),(l.sum(2).max(0)/l.sum(2).min(0)).max(),np.round(l[::90,18].sum(1)))
    np.savez_compressed('design.npz',y=h,angle=a,width=w,ids=names)
