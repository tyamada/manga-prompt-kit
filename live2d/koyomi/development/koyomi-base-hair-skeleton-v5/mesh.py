from source import *
model=np.load(home/'design.npz')
H,A,W=[model[k] for k in ['y','angle','width']]
def tests():
    time=np.arange(721)/120
    z=time*0
    def step(t0,t1):
        v=np.clip((time-t0)/(t1-t0),0,1)
        return v**3*(10+v*(-15+6*v))
    yield 'turn',time*60,z,z,z,z
    bow=36*step(.1,1.4)-70*step(1.4,3.35)+34*step(3.35,4.9)
    yaw=68*(step(.1,1.4)-2*step(1.4,3.35)+step(3.35,4.9))
    lift=step(.1,1.05)-step(3.7,4.9)
    yield 'right',yaw,bow,32*lift,z,lift
    yield 'left',-yaw,bow,z,32*lift,lift
    yield 'both',yaw,bow,48*lift,48*lift,lift
    yield 'switch',-yaw,bow,48*lift*(.5+.5*np.sin(4*time)),48*lift*(.5-.5*np.sin(4*time)),lift
    yield 'stop',58*(step(.35,.75)-2*step(.75,1.35)+step(1.35,1.8)),32*(step(.5,1)-step(1,1.5)),z,z,lift
def clothes(t,r,l,motion):
    # New surfaces from frontal artwork landmarks: neck x512 y334, shoulders x400/622 y347.
    phase=2*np.pi*t/2.1
    out=[]
    for sign,lift in [(-1,r),(1,l)]:
        a,u=np.meshgrid(np.linspace(0,np.pi,13),np.linspace(0,1,10))
        wrinkle=motion*3*np.sin(phase+u*13+a*1.8)
        x=sign*(38+111*u-9*u*lift/48)
        y=-201-19*u**2+lift*(.38+.62*np.sin(1.9*u))+(38+wrinkle)*np.sin(a)
        z=(45+6*u)*np.cos(a)+motion*(18*np.sin(phase*1.5+sign)+12*sign)*u
        out.append(np.stack([x,y,z],-1))
    for collar in [True,False]:
        a,u=np.meshgrid(np.linspace(0,np.pi*2,33),np.linspace(0,1,5))
        rise=r*(1-np.sin(a))*.5+l*(1+np.sin(a))*.5
        if collar:
            x=(36+25*u)*np.sin(a)
            y=-149-21*u-6*np.cos(a)+.34*rise+motion*3*np.cos(phase+3*a)
            z=(38+20*u)*np.cos(a)
        else:
            x=(60+44*u)*np.sin(a)
            y=-170-82*u+.41*rise+motion*4*np.sin(phase+a*3)
            z=(57+14*u+motion*4*np.sin(phase+u*8))*np.cos(a)
        out.append(np.stack([x,y,z],-1))
    return out
def triangles(m):
    a=m[...,:-1,:-1,:].reshape(-1,3);b=m[...,1:,:-1,:].reshape(-1,3)
    c=m[...,:-1,1:,:].reshape(-1,3);d=m[...,1:,1:,:].reshape(-1,3)
    return np.concatenate([np.stack([a,b,c],1),np.stack([b,c,d],1)]).copy()
def stations(y,p):
    vel=np.gradient(np.stack([y,p],1),axis=0)*120
    force=np.gradient(vel,axis=0)*120
    omega=np.repeat([24,20,14,16],[5,4,4,8])[:,None]
    v=np.zeros((21,2));s=v.copy();lag=[]
    for a in force:
        v-=(.42*a+1.5*omega*v+omega**2*s)/120
        s+=v/120;lag.append(np.deg2rad(8*np.tanh(s/8)))
    lag=np.array(lag)
    gain=np.linspace(0,1,9)**2
    h=periodic(H,y)+lag[:,:,1,None]*gain*40
    a=periodic(A,y)+lag[:,:,0,None]*gain
    return h,a,np.maximum(0,periodic(W,y))
def subdiv(x,n):
    i=np.linspace(0,x.shape[-1]-1,n)
    j=np.minimum(i.astype(int),x.shape[-1]-2)
    return x[...,j]+(x[...,j+1]-x[...,j])*(i-j)
def strip(h,a,w,n=65,m=9):
    # Latitude spacing limits chord error at the crown. Below the equator use arc length.
    u=np.where(h>0,np.arcsin(np.clip(h/height,0,1)),h/height)
    z=subdiv(u,n)
    y=height*np.where(z>0,np.sin(z),z)
    r=section(y)
    angle=subdiv(a,n)
    width=np.maximum(.05,subdiv(w,n))
    half=np.arcsin(np.minimum(.995,width/(2*r)))
    theta=angle[...,None]+half[...,None]*np.linspace(-1,1,m)
    return np.stack([r[...,None]*np.sin(theta),np.broadcast_to(y[...,None],theta.shape),r[...,None]*np.cos(theta)],-1).copy()
def initial(h,a,w):
    # Pre-solve trial: original chord width swept along the 3D line with a local frame.
    c=xyz(h,a)
    center=np.stack([subdiv(c[...,j],33) for j in range(3)],-1)
    tangent=np.gradient(center,axis=1)
    d=np.cross(tangent,center)
    d/=np.maximum(norm(d)[...,None],1e-8)
    return center[...,None,:]+d[...,None,:]*np.maximum(.05,w)[...,None,None]*np.array([-.5,.5])[:,None]
