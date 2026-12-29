from coat import *
def align(q,h,p):
    for (k,j,_),d in zip(extras,p):
        i=k*180
        b=h[i,j,:,1:2]+d@view[i]
        lo,hi=span(sheet(b@R[k].T),skin@R[k].T)
        if lo<1 and hi>-1:d[:,:,2]+=min(lo-3,hi+3,key=abs)
def attach(q,h,p,ang,g,legacy=False):
    align(q,h,p)
    result=[[] for _ in range(N)]
    for (k,j,_),d in zip(extras,p):
        f=np.arange(-179,180)
        ids=(k*180+f)%N
        w=(1+np.cos(np.pi*f/180))*.5
        dv=transform(view[ids].transpose(0,2,1),np.broadcast_to(d,(len(ids),*d.shape)))
        if k==7 and j==16:dv*=np.maximum(.015,1-g[ids,None,None,None]*1.42)
        # Rotate the cover and the lock by exactly the same angle.
        u=normalized(q[ids,j,5:].mean(1)*[1,0,1])[:,None,None]
        a=ang[ids,j-9,None,None,None]
        c=np.cos(a);s=np.sin(a)
        x=dv[:,12:]
        z=(x*u).sum(-1,keepdims=True)
        y=x[...,1:2]
        dv[:,12:]=x+u*(z*(c-1)-y*s)+[0,1,0]*(y*(c-1)+z*s)
        # Keep the split ends inside the host's cleared shoulder arc.
        dv[:,16:]*=(1-np.tanh(g[ids,None,None,None]*6)*np.clip(np.arange(17)/6,0,.996)[None,:,None,None])
        correction=np.zeros((len(ids),33,1,3))
        if (k,j) in [(1,17),(7,16),(3,15),(5,18)]:
            # Orbit the silhouette on the observed depth hemisphere.
            w=w**2
            z=np.sign(d[0,0,2])*view[ids,2]
            correction+=(4*w*(1-w))[:,None,None,None]*z[:,None,None]*144*np.clip((33-np.arange(33))/12,0,1)[None,:,None,None]
            if j==17 and k==1 and not legacy:
                correction*=1-np.minimum(1,g[ids,None,None,None]*1.5)*np.clip((np.arange(33)-25)/6,0,1)[None,:,None,None]
        direction=normalized(h[ids,j,:,1:2]*[1,.25,1])
        def build():
            b=h[ids,j,:,1:2]+w[:,None,None,None]*dv+correction
            return np.concatenate([h[ids,j,:1],b],1)
        for _ in range(25):
            b=build()
            ix=frames_contact(b)
            if ix.max()<0:break
            bad=np.where(ix>=0)[0]
            if 179 in bad and g[ids[179]]==0:raise ValueError((k,j))
            for a in bad[::4]:
                row=max(0,ix[a]//4-1)
                width=min(15,max(2,abs(f[a])*.6))
                u=np.exp(-.5*((f-f[a])/width)**2)*np.minimum(1,(f/max(1,abs(f[a])))**2+g[ids]*5)
                v=np.exp(-.5*((np.arange(33)-row)/6)**2)
                correction+=direction*(u*w**.25)[:,None,None,None]*v[None,:,None,None]*1.4
        for i,r in zip(ids,build()):result[i].append((j,r))
    return result
def panels(rows,i,m,patch):
    yield from patch[i]
def short_swing(q,h,g):
    # Lift the tips of the short locks where the full pitch reaches the shoulder.
    for j in [5]:
        theta=.88*np.sin(np.minimum(g*1.48,1)*np.pi/2)**2*np.exp(-.5*(((yaw-20+180)%360-180)/23)**2)
        d=normalized(q[:,j,5:].mean(1)*[1,0,1])[:,None]
        pivot=q[:,j,4:5].copy()
        c=np.cos(theta)[:,None,None];s=np.sin(theta)[:,None,None]
        def turn(x):
            v=x-pivot
            z=(v*d).sum(2,keepdims=True);y=v[...,1:2]
            return x+d*(z*(c-1)-y*s)+[0,1,0]*(y*(c-1)+z*s)
        q[:,j,4:]=turn(q[:,j,4:])
        h[:,j,16:]=turn(h[:,j,16:].reshape(N,-1,3)).reshape(N,17,3,3)
        h[:,j,:,1]=spine(q[:,j])
