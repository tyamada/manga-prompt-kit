from pathlib import Path
import numpy as np, json, ctypes as ct, subprocess,tempfile
here=Path(__file__).resolve().parent
art=here.parent/'koyomi-base-hair-art-v1'
ref=json.loads((here.parent/'koyomi-base-hair-skeleton-v1/observations.json').read_text())
palette=json.loads((art/'palette.json').read_text())
names=list(palette)
folder=tempfile.TemporaryDirectory()
lib=folder.name+'/contact.so'
subprocess.run(['c++','-std=c++17','-O3','-shared','-fPIC',str(here/'contact.cpp'),'-o',lib],check=True)
test=ct.CDLL(lib).check
test.argtypes=[ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_double,ct.c_int,ct.c_int]
test.restype=None
def contact(x,pad=0,solve=False,mode=0):
    assert x.flags.c_contiguous and x.dtype==np.float64 and x.shape[1:]==(21,9,3)
    result=np.empty((len(x),3))
    test(len(x),x.ctypes.data,result.ctypes.data,pad,solve,mode)
    return result
def length(x):return np.linalg.norm(x,axis=-1)
def rotation(yaw,pitch=0):
    a,b=np.deg2rad(yaw),np.deg2rad(pitch)
    c,s=np.cos(a),np.sin(a)
    h,k=np.cos(b)+0*c,np.sin(b)+0*c
    return np.stack([c,0*c,-s,-s*k,h,-c*k,s*h,k,c*h],-1).reshape(c.shape+(3,3))
R=rotation(np.arange(8)*45)
def observations():
    uv=np.full((8,21,9,2),np.nan)
    for i,k in enumerate(names):
        for a,row in ref['curves'][k].items():
            cam=ref['cameras'][a]
            uv[int(a)//45,i]=(np.array(row['line'])-[cam['cx'],cam['top']+115])*[1,-1]
    return uv
uv=observations()
def project(x):return np.einsum('aij,aklj->akli',R[:,:2],x)
def design():
    # Triangulate with robust reprojection weights and separate strand roots.
    p=np.zeros((21,9,3))
    for k in range(21):
        idx=np.isfinite(uv[:,k,0,0])
        A=R[idx,:2].reshape(-1,3)
        b=uv[idx,k].transpose(0,2,1).reshape(-1,9)
        for j in range(9):
            w=np.ones(len(A))
            for _ in range(10):
                v=np.linalg.lstsq(A*w[:,None],b[:,j]*w,rcond=None)[0]
                w=(1+((A@v-b[:,j])/19)**2)**(-.25)
            p[k,j]=v
    p[13:,:,2]=np.minimum(p[13:,:,2],-np.array([0,15,42,70,80,80,68,55,45]))
    p[:9,:,2]=np.maximum(p[:9,:,2],45)
    p[:5,0]=[[x,101,78] for x in [-17,-4,9,22,35]]
    p[13:,0]=[[x,127,-17] for x in np.arange(8)*11-38.5]
    for i,s in [(5,-1),(7,1)]:
        p[i:i+2,0]=[[74*s,65,70],[67*s,52,86]]
        p[i+4:i+6,0]=[[73*s,87,42],[65*s,83,62]]
    x=p[None].copy()
    for _ in range(80):
        x[:,:,1:-1]+=.12*np.diff(x,2,axis=2)
        x[:,:,1:]+=.08*(p[:,1:]-x[:,:,1:])
        contact(x,4,True)
    for _ in range(20):contact(x,4,True)
    base=x[0]
    delta=np.einsum('aij,akli->aklj',R[:,:2],np.nan_to_num(uv-project(np.broadcast_to(base,(8,21,9,3)))))
    raw=base+delta
    # Saturate high-disparity strokes and spread corrections over neighbouring views.
    cap=np.array([0,4,8,12,16,20,24,28,32])[None,None,:,None]
    delta*=cap/np.sqrt(1+cap**2+length(delta)[...,None]**2)
    refshape=base+spline(delta,np.arange(0,360,3))
    x=refshape.copy()
    target=length(np.diff(base,axis=1))[None,:,:,None]
    for i in range(260):
        if i<100:x+=.035*(refshape-x)
        x+=.29*(np.roll(x,1,0)+np.roll(x,-1,0)-2*x)
        d=np.diff(x,axis=2)
        e=d*(1-target/length(d)[...,None])*.42
        x[:,:,1:]-=e
        x[:,:,1:-1]+=e[:,:,1:]
        contact(x,2.7,True)
    print('base',contact(base[None]),'static',contact(x).min(0),'err',np.nanmean(length(project(x[::15])-uv)),'jump',length(np.roll(x,1,0)-x).max())
    return base,raw,x
def spline(x,angle):
    u=np.asarray(angle)*len(x)/360
    i=np.floor(u).astype(int)
    t=(u-i).reshape((-1,)+(1,)*(x.ndim-1))
    a,b,c,d=[x[(i+j)%len(x)] for j in [-1,0,1,2]]
    return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))

def run(grid,yaw,pitch,fps=120,correct=True):
    # Torsion spring driven by angular acceleration. Rest state includes gravity sag.
    speed=np.gradient(np.array([yaw,pitch]).T,axis=0)*fps
    accel=np.gradient(speed,axis=0)*fps
    state=np.zeros((21,2));vel=state.copy()
    freq=np.array([23]*5+[19]*4+[13]*4+[15]*8)[:,None]
    lag=[]
    for a in accel:
        vel+=(-.52*a-1.42*freq*vel-freq**2*state)/fps
        state+=vel/fps
        lag.append(10*np.tanh(state/10))
    lag=np.array(lag)
    rest=spline(grid,yaw)
    w=(np.arange(9)/8.)**2
    # Inertia acts about the head centre with zero displacement at attachments.
    def swing(f):
        ang=lag[:,:,:,None]*w*f
        rot=rotation(ang[:,:,0],ang[:,:,1])
        return np.einsum('nfij,nflj->nfli',rotation(yaw,pitch)[:,None],np.einsum('nflij,nflj->nfli',rot,rest)).copy()
    x=swing(1.)
    def resolve(x,fix=False):
        # Head ellipsoid rotates with the skull. Other contacts are in torso space.
        mat=rotation(yaw,pitch)
        local=np.einsum('nji,nklj->nkli',mat,x).copy()
        # local solve only skull and hair, torso solve only shoulders and hair
        a=contact(local,.75,fix,1)
        if fix:x[:]=np.einsum('nij,nklj->nkli',mat,local)
        b=contact(x,.75,fix,2)
        return np.stack([a[:,0],b[:,1],b[:,2]],1)
    before=resolve(x)
    if correct:
        initial=x.copy()
        for _ in range(6):resolve(x,True)
        correction=x-initial
        for _ in range(12):
            correction[1:-1]=.25*(correction[:-2]+2*correction[1:-1]+correction[2:])
        x[:]=initial+correction
        goal=length(np.diff(rest,axis=2))[...,None]
        for _ in range(16):
            for _ in range(3):
                d=np.diff(x,axis=2)
                e=d*(1-goal/length(d)[...,None])*.47
                x[:,:,1:]-=e
                x[:,:,1:-1]+=e[:,:,1:]
            resolve(x,True)
    return x,before,resolve(x),lag
