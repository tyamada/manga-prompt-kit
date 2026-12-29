from build import *
import csv
data=np.load('design.npz')
X,L=data['xyz'],data['lengths']
scalp=np.array([92.,115.,100.])
anchor=np.array([0.,115.,0.])
link=39.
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

def bridge(p):
    # Two equal rigid links from the fixed crown to visible station zero.
    d=p-anchor
    axis=unit(d)
    normal=unit(np.array([0,1,0])-axis*axis[...,1:2])
    hinge=(p+anchor)*.5+normal*np.sqrt(link**2-(d*d).sum(-1,keepdims=True)/4)
    return np.stack([np.broadcast_to(anchor,p.shape),hinge,p],-2)
def closest(q):
    p=q[...,:-1,:];d=np.diff(q,axis=-2)
    t=np.clip(-(p*d).sum(-1,keepdims=True)/(d*d).sum(-1,keepdims=True),0,1)
    return p+d*t,t
import tempfile,ctypes as ct,subprocess
tmp=tempfile.TemporaryDirectory()
so=tmp.name+'/shell.so'
subprocess.run(['c++','-O3','-shared','-std=c++17','-fPIC','shell.cpp','-o',so],check=True)
roof=ct.CDLL(so).roof
roof.argtypes=[ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p];roof.restype=None
def check(world,cloth,pad=1.):
    out=np.empty((len(world),21))
    for b,c,v in zip(world,cloth,out):
        a=b.copy();a[...,1]-=pad-1.
        roof(9,a.ctypes.data,c.ctypes.data,len(c),v.ctypes.data)
    return out
def smooth(x,n):
    for _ in range(n):
        x[1:-1]+=.32*(x[2:]+x[:-2]-2*x[1:-1])
    return x
def head(q):
    z,t=closest(q/scalp)
    return norm(z)
def push(q):
    for step in range(6):
        z,t=closest(q/scalp)
        i,j=np.where(norm(z).min(-1)<1.00085)
        if not len(i):break
        k=norm(z[i,j]).argmin(-1)
        normal=z[i,j,k]
        q[i,j]+=((1.001/norm(normal)-1)[:,None]*normal*scalp)[:,None,:]
    return q
def trial(y,p,r,l,v):
    m=rot(y,p)
    cloth=[np.concatenate([triangles(g) for g in clothes(i/120,*vals)]).copy() for i,vals in enumerate(zip(r,l,v))]
    q=pose(sample(X,y),L)
    return m,q,cloth

def envelope(v,span):
    a=np.maximum.reduce([np.roll(v,i,0) for i in range(-span,span+1)])
    w=np.hanning(span*2+3)[1:-1];w/=w.sum()
    out=sum(t*np.roll(a,i-span,0) for i,t in enumerate(w))
    time=np.arange(len(v))
    fade=np.clip(np.minimum(time,time[::-1])/18,0,1)
    return out*(fade*fade*(3-2*fade))[:,None]
def flutter(y,p,q):
    accel=np.gradient(np.gradient(np.stack([y,p],1),axis=0),axis=0)*14400
    s=np.zeros((21,2));vel=s.copy();seq=[]
    omega=np.repeat([25.,21.,15.,16.],[5,4,4,8])[:,None]
    for f in accel:
        vel-=(.38*f+1.55*omega*vel+omega**2*s)/120
        s+=vel/120;seq.append(7*np.tanh(s/7))
    tilt=np.array(seq)[...,None]*(np.arange(1,9)/8)**2
    d=np.einsum('fklij,fklj->fkli',rot(tilt[:,:,0],tilt[:,:,1]),np.diff(q,axis=2))
    return q[:,:,:1]+np.cumsum(np.concatenate([np.zeros_like(q[:,:,:1]),d],2),2)
def process(name,y,p,r,l,v):
    m,rest,c=trial(y,p,r,l,v)
    q=flutter(y,p,rest)
    if name!='turn':
        q=pose(smooth(q,16 if name=='stop' else 80),L)
    # Rigid translation for head clearance, filtered over time.
    change=push(q.copy())[:,:,0]-q[:,:,0]
    corr=smooth(change.copy(),12)
    if name=='turn':corr*=np.minimum(1,(np.sin(np.deg2rad(y*4))*10)**2)[:,None,None]
    q+=corr[:,:,None]
    q=push(q)
    world=transform(m,q)
    before=check(world,c)
    cum=np.zeros_like(before)
    point=world[:,:,3:4]
    arm=world-point
    direction=world[:,:,-1].copy();direction[:,:,1]=0
    direction=unit(direction)[:,:,None,:]
    a=(arm*direction).sum(-1);b=arm[...,1]
    trialworld=world
    for _ in range(10):
        pen=check(trialworld,c,1 if name=='turn' else 5.8)
        if pen.max()<1e-7:break
        angle=np.arctan2((pen+.6*(pen>.01))*1.12,np.maximum(85,a[:,:,-1]))
        cum+=envelope(angle,7 if name=='turn' else 34)
        cs=np.cos(cum)[...,None];sn=np.sin(cum)[...,None]
        arm2=arm+direction*((cs-1)*a-sn*b)[...,None]
        arm2[...,1]=cs*b+sn*a
        trialworld=point+arm2
        trialworld[:,:,:3]=world[:,:,:3]
    x=transform(m.transpose(0,2,1),trialworld)
    if name!='turn':
        x=pose(smooth(x,18 if name=='stop' else 118),L)
        adjust=push(x.copy())[:,:,0]-x[:,:,0]
        x+=smooth(adjust,30)[:,:,None]
        x=push(x)
        trialworld=transform(m,x)
    return x,c,before,check(trialworld,c),cum
if __name__=='__main__':
    for name,*args in tests():
        x,c,bad,after,angle=process(name,*args)
        print(name,head(x).min(),after.max(),np.rad2deg(angle.max()),norm(np.diff(x,axis=0)).max(),norm(np.diff(x,2,axis=0)).max(),norm(x[-1]-x[0]).max(),flush=True)
        if name=='turn':print('err',np.nanmax(norm(transform(R[:,:2],x[:-1:90])-uv)))
