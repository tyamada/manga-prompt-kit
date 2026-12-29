from geometry import *
N=1440
yaw=np.arange(N)/4
pitch=32*np.sin(np.deg2rad(2*yaw))
view=rot(yaw)
raised=rot(yaw,pitch)
def scene():
    model=np.load('clear.npz')
    q,L=model['q'],model['L']
    offsets=ribbon_data()
    frames=np.empty((N,21,9,3));frames[::2]=q
    frames[1::2]=enforce((q+np.roll(q,-1,0))/2,L)
    cloth=[]
    for f,x in enumerate(frames):
        i=f//2
        cloth.append(bands(x,yaw[f],offsets[i] if f%2==0 else (offsets[i]+offsets[(i+1)%720])*.5))
    return frames,L,np.array(cloth)
def extra_mesh(row,angle,outline):
    M=rot(angle)
    ab=outline@M[:2];z=row[:,1]@M[2]
    axis=normalized(ab[0]-ab[1]);axis[0]=axis[1];axis[-1]=axis[-2]
    return z[:,None,None]*M[2]+np.stack([ab[0]+.625*axis,ab.mean(0),ab[1]-.625*axis],1)
def spread(x,sigma,axis=0,wrap=True):
    # Smooth majorant of a nonnegative required clearance.
    n=int(sigma*2)
    w=np.exp(-.5*(np.arange(-n,n+1)/sigma)**2)
    w/=w.sum()
    def shift(v,i):
        return np.roll(v,i,axis) if wrap else v.take(np.clip(np.arange(v.shape[axis])+i,0,v.shape[axis]-1),axis)
    peak=np.maximum.reduce([shift(x,i) for i in range(-n,n+1)])
    return sum(a*shift(peak,i) for a,i in zip(w,range(-n,n+1)))
def clearance(h,d):
    # For each strip interval find a separating plane valid over its entire width.
    out=[]
    for i in range(0,len(h),40):
        margin=(h[i:i+40]@A.T-limit).min(2)
        span=np.minimum(margin[:,1:],margin[:,:-1])
        speed=(d[i:i+40]@A.T)[:,None]
        need=np.where(speed>.05,(1.25-span)/np.maximum(.05,speed),1e4).min(-1)
        need[span.max(-1)>1.25]=0
        out.append(np.maximum(np.pad(need,((0,0),(1,0))),np.pad(need,((0,0),(0,1)))).clip(0))
    return np.concatenate(out)
def turn_out(x,theta):
    c=np.cos(theta);s=np.sin(theta)
    a,b,z=np.moveaxis(x,-1,0)
    dx,dz=-.8,.6
    horiz=dx*a+dz*z
    shift=(c-1)*horiz-b*s
    return np.stack([a+dx*shift,b*c+horiz*s,z+dz*shift],-1)
def swing(x,h,ang):
    k=1
    p=x[:,k]
    out=x.copy()
    out[:,k:]=p[:,None]+turn_out(x[:,k:]-p[:,None],ang[:,None])
    factor=np.clip((np.arange(33)-4*k+4)/8,0,1)
    factor=factor*factor*(3-2*factor)
    w=p[:,None,None]+turn_out(h-p[:,None,None],ang[:,None,None]*factor[None,:,None])
    return out,w
def coat_safe(w):
    # Reject any interval without a separating plane against a padded envelope.
    margin=np.full(len(w),np.inf)
    for x,y,r in [(-101,-159,[65,42,52]),(101,-159,[65,42,52]),(0,-170,[88,39,92])]:
        u=(w[:,14:]-[x,y,0])/r
        n=normalized(u.mean(2))
        v=normalized(n[:,1:]+n[:,:-1])
        a=np.einsum('nijk,nik->nij',u[:,1:],v)
        b=np.einsum('nijk,nik->nij',u[:,:-1],v)
        margin=np.minimum(margin,np.minimum(a,b).min((1,2)))
    return margin
def lift(x,w):
    take=np.zeros(N)
    for deg in range(0,85,2):
        idx=np.where(take==deg)[0]
        if not len(idx):break
        _,v=swing(x[idx],w[idx],np.full(len(idx),np.deg2rad(deg)))
        z=transform(raised[idx],v)
        take[idx[coat_safe(z)<1.04]]+=2
    print('required',take.max(),take[::90])
    theta=spread(np.deg2rad(take),25)
    kernel=np.exp(-.5*(np.fft.rfftfreq(N)*2*np.pi*60)**2)
    theta=np.fft.irfft(np.fft.rfft(theta)*kernel)
    theta+=max(0,(np.deg2rad(take)-theta).max())
    p,v=swing(x,w,theta)
    print('swing',np.rad2deg(theta).max(),coat_safe(transform(raised,v)).min(),gap(p).min())
    stats9(p)
    return p,v,theta
def stats9(p):
    for order in [1,2]:
        print(order,norm(np.diff(np.concatenate([p,p[:2*order]])[::2],order,axis=0)).max())
def correct(q,h):
    signs=np.array([-1,1,1,1,1,1,-1,-1])
    phase=np.unwrap(np.arctan2(signs*R[:,2,0],signs*R[:,2,2]))
    a=np.arange(N)//180
    t=np.arange(N)%180/180.
    # Ease in/out across the key, with bounded angular speed during the change of side.
    cut=.12
    t=np.where(t<cut,t*t/(2*cut),np.where(t>1-cut,1-cut-(1-t)**2/(2*cut),t-cut/2))/(1-cut)
    t+=.05*np.sin(2*np.pi*t)
    angle=phase[a]+t*((phase[(a+1)%8]-phase[a]+np.pi)%(2*np.pi)-np.pi)
    d=np.stack([np.sin(angle),angle*0,np.cos(angle)],1)
    need=clearance(h[:,18],d)
    mag=spread(spread(need,1,1,False),12)
    b6=mag[:,:,None]*d[:,None]
    b6[:,0]=0
    h[:,18]+=b6[:,:,None,:]
    print('gap',gap(h[:,18]).min(),norm(b6[:,0]).max(),mag.max())
    patches=[]
    for key,n,e in extras:
        i=180*key
        patch=extra_mesh(h[i,n],key*45,e)
        if n==18:
            patch=extra_mesh(h[i,n]-b6[i,:,None],key*45,e)
            direction=d[i:i+1]
            req=clearance(patch[None],direction)
            patch+=spread(req,1,1,False)[0,:,None,None]*direction[0]
            if key==5:
                # A broad, view-specific cover in the rear three-quarter illustration.
                # Fit its own depth surface outside the neighboring locks, not their centerlines.
                M=view[i]
                cloud=np.vstack([V,h[i].reshape(-1,3)])@M.T
                panel=patch@M.T
                lateral=np.maximum(0,np.maximum(panel[:,:,0].min(1)[:,None]-cloud[:,0],cloud[:,0]-panel[:,:,0].max(1)[:,None]))
                vertical=np.maximum(abs(cloud[:,1]-panel[:,1,1,None])-9,0)
                front=(cloud[:,2]-1.6*(lateral+vertical)).max(1)+4
                patch+=np.maximum(0,front-panel[:,1,2])[:,None,None]*M[2]
        if key==7 and n==16:
            u=np.clip((np.arange(33)-16)/12,0,1)
            patch+=45*(u*u*(3-2*u))[:,None,None]*view[i,2]
        patches.append(patch)
    p,v,theta=lift(q[:,9],h[:,9])
    return b6,np.array(patches),p,v,theta
if __name__=='__main__':
    q,L,h=scene()
    b6,patches,p,v,theta=correct(q,h)
    print('max angle',np.rad2deg(theta).max())
    np.savez_compressed('response.npz',back=b6,patches=patches,lift=theta)
