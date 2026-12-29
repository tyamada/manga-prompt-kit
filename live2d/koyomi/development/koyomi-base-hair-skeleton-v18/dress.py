from fit11 import *
ids=[1,7,9,16,17,18]
def load_scene():
    q,l,h,p,t=prebalance()
    data=np.load('balance.npz')
    d=data['delta']
    affected=data['ids'].tolist()
    h[:,affected]+=d[:,:,None,None]
    for j,(k,n,_) in enumerate(extras):
        if n in affected:p[j]+=d[k*180,affected.index(n)]
    return q,l,h,p,t
def boost(r,g,M,finish):
    f=np.arctan2(-M[0,2],M[0,0])*720/np.pi
    depth=(18*np.exp(-(((f-170+720)%1440-720)/161)**4)+25*np.exp(-(((f-80+720)%1440-720)/79)**4))*g*g
    r[[7,8]]+=depth*np.exp(-(((f-90+720)%1440-720)/116)**4)*M[2]
    r[[19,20]]+=(depth+12*g*g*np.exp(-(((f-230+720)%1440-720)/93)**4))*M[2]
    if not finish:return r
    f=f%1440
    def fade(x):
        x=np.clip(x,0,1)
        return x*x*(3-2*x)
    offset=fade((f-380)/185)*view[770,2]*8*4*g*(1-g)
    r[20]-=offset*fade((1030-f)/216)
    r[19]-=offset*fade((643-f)/76)
    return r
def prebalance():
    q,l,h,p,t=base_flow()
    d=np.load('weave.npz')['d']
    h[:,[3,8,11,12,19,20]]+=d[:,:,None,None]
    for j,(k,n,_) in enumerate(extras):
        if n==20:p[j]+=d[k*180,5]
    return q,l,h,p,t
def base_flow():
    q,l,h,p,t=baseline()
    delta=np.load("flow.npz")["delta"]
    h[:,[0,8,20,11,7]]+=delta[:,:,None,None]
    for j,(k,n,_) in enumerate(extras):
        if n==20:p[j]+=delta[k*180,2]
    return q,l,h,p,t
def baseline():
    q,l,h,p,t=foundation()
    data=np.load('separation.npz')
    delta=data['shift']
    h[:,7]+=data['edge'][:,:,None]
    h[:,[7,8,20,12]]+=delta[:,:,None,None]
    for j,(k,n,_) in enumerate(extras):
        if n==20:p[j]+=delta[k*180,2]+14*view[k*180,2]
    return q,l,h,p,t
def foundation():
    q,l,h,p,t=raw_scene()
    h[:,[6,8,11,12]]+=np.load('layers.npz')['mods'][:,:,:,None]
    return q,l,h,p,t
def raw_scene():
    q,l,h,_,t=initial()
    data=np.load('fit.npz')
    h[:,ids]+=data['mods'][:,:,:,None]
    return q,l,h,data['panels'],t
def bend(h,g,M,finish=True):
    # Use a common smooth floor on the garment and redirect the excess length outwards.
    if not g:return h
    # Softly distribute changes in the direction of the tips over neighbouring angles.
    phase=np.arctan2(-M[0,2],M[0,0])
    tipWeight=np.clip((np.arange(33)-12)/9,0,1)
    drift2=np.zeros(3)
    for frame,width,strength,axis in [(250,39,.20,[-.3,0,1]),(1181,43,.57,[0,0,-1]),(1354,38,.45,[-1,.5,0]),(1438,24,.42,[-.5,.7,.7])]:
        z=(phase*720/np.pi-frame+720)%1440-720
        drift2+=np.array(axis)*(strength*z/2*np.exp(-.5*(z/width)**2))
    h=h+tipWeight[:,None,None]*g*g*drift2
    y=h@M[1]
    upper=max(-147+14.88*g,-165+48*g)
    rise=.89*13*np.logaddexp(0,(upper+4+13*g-y)/13)
    a=min(g/.36,1.)
    rise*=a*a*(3-2*a)
    side=h-y[...,None]*M[1]
    field=side/np.sqrt(35**2+(side*side).sum(-1,keepdims=True))
    # Guide the ends away from the underside of the tilted head.
    tilt=M[2,1]/.53
    tip=np.clip((-h[...,1]-30)/105,0,1)
    sector=np.clip((M[0,2]-.05)/.4,0,1)
    drift=64*max(tilt,0)**1.2*tip*tip*(3-2*tip)*(.67+.33*sector*sector*(3-2*sector))
    rise*=np.clip(-y/40,0,1)
    # Reduce the shoulder response on the far side of the garment.
    depth=h@M[2]+drift
    remote=np.clip((abs(depth)-90)/85,0,1)
    rise*=1-.4*remote*remote*(3-2*remote)
    result=h+rise[...,None]*M[1]+drift[...,None]*M[2]+(rise*.12*(1-tilt**2))[...,None]*field
    if h.ndim==4:
        r=result[11:13]
        side=r-(r@M[1])[...,None]*M[1]
        force=np.clip((-h[11:13,...,1]-12)/65,0,1)
        f=phase*720/np.pi
        strength=6+50*np.exp(-((f-164)/134)**4)+34*np.exp(-(((f-900+720)%1440-720)/105)**4)
        r+=g*g*strength*(force**2*(3-2*force))[...,None]*side/np.sqrt(400+(side**2).sum(-1,keepdims=True))
        result[11]-=M[2]*(14*np.exp(-(((f-900+720)%1440-720)/70)**4)*4*g*(1-g))
        reach=np.exp(-(((f-900+720)%1440-720)/152)**4)
        fall=np.clip((((f-900+720)%1440-720)+2)/146,0,1)
        zone=np.exp(-(((f-930+720)%1440-720)/19)**4)
        result[19]+=(M[0]*(-7*zone)-M[2]*2.1*zone)*4*g*(1-g)
        result[19]+=M[2]*(6.35*np.exp(-(((f-940+720)%1440-720)/66)**4)*4*g*(1-g))
        result[20]+=M[2]*(17*reach*4*g*(1-g)*(1-fall*fall*(3-2*fall)))
        boost(result,g,M,finish)
    return result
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
def motion(q,h,t,g):
    wt=np.exp(-(np.minimum(np.arange(N),N-np.arange(N))/185)**4)
    amount=1-(1-g)**3*(1-wt)-wt*(1-g)**6.5
    return swing(q[:,9],h[:,9],t*amount)
if __name__=='__main__':
    q,l,h,patch,t=load_scene()
    skin=np.ascontiguousarray(V[F])
    for g in [0,.025,.05,.1,.15,.25,.5,1]:
        p,w=motion(q,h,t,g)
        m=rot(yaw,g*pitch);coat=body(48*g)
        rr=[(1,0),(7,19),(9,0),(16,18),(17,18),(18,19)]
        coll={}
        for i in range(0,N,4):
            tri=pose_at(h,patch,w[i],i,g,m[i])
            for a,b in rr+[(j,21) for j in (9,16,18)]+[(j,22) for j in range(9,21)]:
                if b==22:
                    if (tri[a]@m[i,1]).min()>coat[...,1].max():continue
                    A=tri[a]@m[i].T;B=coat
                else:
                    A=tri[a];B=skin if b==21 else tri[b]
                if contact(A,B):coll.setdefault((a,b),[]).append(i)
        print(g,{k:(len(v),min(v),max(v)) for k,v in coll.items()},flush=True)
