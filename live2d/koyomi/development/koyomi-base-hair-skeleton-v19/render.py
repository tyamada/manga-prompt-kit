from base import *

# Fixed sockets on triangles of the head reconstructed from the eight silhouettes.
skin=V[F]
socket=np.argmin(norm(skin.mean(1)[:,None]-np.load('clear.npz')['q'][:,:,0].mean(0)),axis=0)
def sockets(rows,m):
    root=rows[:,0]
    tri=skin[socket]
    foot=np.stack([tri[:,0],tri.mean(1),tri[:,1]],1)
    u=root[:,1]-foot[:,1]
    side=np.cross(u,m[2])
    # bounded taper even for a socket seen end-on
    width=side/np.sqrt(64+norm(side)[:,None]**2)*5
    return np.stack([foot,.45*foot[:,1:2]+.55*root[:,1:2]+width[:,None]*np.array([-1,0,1])[None,:,None],root],1)
def spine(q):
    a=np.arange(33)/4
    b=a.astype(int).clip(0,7)
    return q[...,b,:]+(a-b)[:,None]*np.diff(q,axis=-2)[...,b,:]
def load_scene():
    q,L,h=scene()
    # Round each slope corner locally, pinning the measured outline exactly.
    for i in range(0,N,180):
        lo,hi=h[i-16]-h[i],h[(i+16)%N]-h[i]
        for j in range(1,16):
            w=j/16
            delta=-.5*w*(1-w)**2*(lo+hi)
            for d in [-j,j]:h[(i+d)%N,:,1:-1,::2]+=delta[:,1:-1,::2]
    h[:,:,:,1]=spine(q)
    patch=[]
    for k,n,e in extras:
        m=R[k]
        a=h[k*180,n]
        patch.append((extra_mesh(a,k*45,e)-a[:,1:2])@m.T)
    return q,L,h,patch,None
def panels(rows,i,m,patch):
    for (k,n,_),d in zip(extras,patch):
        t=abs((i-k*180+720)%1440-720)/180
        if t>=1:continue
        w=(1+np.cos(np.pi*t))/2
        r=rows[n,:,1:2]+w*(d@view[i])
        yield n,np.concatenate([rows[n,:1],r])
def motion(q,h,t,g):
    # One rigid rotation around the first joint for both rails and bones.
    a=.12*g
    p=q[:,9,1]
    x=q[:,9].copy();r=h[:,9].copy()
    x[:,1:]=p[:,None]+turn_out(x[:,1:]-p[:,None],a[:,None])
    r[:,4:]=p[:,None,None]+turn_out(r[:,4:]-p[:,None,None],a[:,None,None])
    r[:,:,1]=spine(x)
    return x,r
