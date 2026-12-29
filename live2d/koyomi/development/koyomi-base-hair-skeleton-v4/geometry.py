import numpy as np,json,re,xml.etree.ElementTree as ET
from pathlib import Path
home=Path(__file__).resolve().parent
art=home.parent/'koyomi-base-hair-art-v1'
measure=json.loads((home.parent/'koyomi-base-hair-skeleton-v1/observations.json').read_text())
palette=json.loads((art/'palette.json').read_text())
names=list(palette)
def norm(p):return np.linalg.norm(p,axis=-1)
def at(p,n):
    l=np.r_[0,np.cumsum(norm(np.diff(p,axis=0)))]
    return np.stack([np.interp(np.linspace(0,l[-1],n),l,c) for c in p.T],1)
def sides(path):
    tok=re.findall('[A-Za-z]|-?[0-9.]+',path)
    a=np.array(tok[1:3],float);start=a.copy();i=3;parts=[]
    while tok[i]!='Z':
        if tok[i].isalpha():op=tok[i];i+=1
        count=dict(C=6,L=2,Q=4)[op]
        v=[a,*np.array(tok[i:i+count],float).reshape(-1,2)]
        i+=count;a=v[-1]
        t=np.linspace(0,1,90)[:,None]
        while len(v)>1:v=[p*(1-t)+q*t for p,q in zip(v,v[1:])]
        parts.append(v[0])
    if norm(start-a)>.001:parts.append(np.array([a,start]))
    j=1+np.argmax([v[-1,1] for v in parts[:-1]])
    return np.stack([at(np.concatenate(parts[:j]),33),at(np.concatenate(parts[j:])[::-1],33)])
def extract():
    axes=np.full((8,21,9,2),np.nan)
    edges=np.full((8,21,2,33,2),np.nan)
    for i in range(8):
        name='%03d'%(45*i);cam=measure['cameras'][name];o=[cam['cx'],cam['top']+115]
        groups={}
        def walk(g,M):
            for op,arg in re.findall(r'(\w+)\(([^)]*)\)',g.get('transform','')):
                p=list(map(float,arg.split()))
                if op=='translate':M=M@np.array([[1,0,p[0]],[0,1,(p+[0])[1]],[0,0,1]])
                elif op=='scale':M=M@np.diag([*p,1])
                elif op=='rotate':assert not any('data-lock' in v.attrib for v in g.iter())
            if 'data-lock' in g.attrib:
                d=g[1].get('d')
                groups.setdefault(g.get('data-lock'),[]).append((d,M))
            else:
                for v in g:walk(v,M)
        walk(ET.parse(art/'locks/all'/f'{name}.svg').getroot(),np.eye(3))
        for k,items in groups.items():
            j=names.index(k)
            path,M=items[-2 if i in [3,5] and len(items)>1 and items[-1][0].startswith('M171 44') else -1]
            e=(sides(path)@M[:2,:2].T+M[:2,2]-o)*[1,-1]
            # Keep winding consistent through mirrored poses.
            if np.sum((e[0,1:,0]-e[1,1:,0])*np.diff(e.mean(0)[:,1])-(e[0,1:,1]-e[1,1:,1])*np.diff(e.mean(0)[:,0]))<0:e=e[::-1]
            edges[i,j]=e
            axes[i,j]=(np.array(measure['curves'][k][name]['line'])-o)*[1,-1]
    return axes,edges
uv,edge=extract()
visible=np.isfinite(uv[:,:,0,0])
assert visible.sum()==131 and np.isfinite(edge[visible]).all()
def rot(y,p=0):
    t=np.deg2rad(y);b=np.deg2rad(p)
    c,s=np.cos(t),np.sin(t);u,v=np.cos(b)+0*t,np.sin(b)+0*t
    return np.stack([c,t*0,-s,-s*v,u,-c*v,s*u,v,c*u],-1).reshape(t.shape+(3,3))
R=rot(np.arange(8)*45)
def transform(m,x):return np.einsum('fij,f...j->f...i',m,x)
def periodic(x,y):
    u=np.asarray(y)*(len(x)/360)
    i=np.floor(u).astype(int)
    t=(u-i).reshape((-1,)+(1,)*(x.ndim-1))
    a,b,c,d=[x[(i+j)%len(x)] for j in [-1,0,1,2]]
    return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))
def fit():
    # Solve each keypoint from the annotated strokes. Bias rear locks toward rear views.
    base=np.empty((21,9,3))
    for j,k in enumerate(names):
        ok=visible[:,j]
        A=R[ok,:2].reshape(-1,3)
        weight=np.where(np.arange(8)%4==0,2.,1.)[ok].repeat(2)[:,None]
        b=uv[ok,j].transpose(0,2,1).reshape(-1,9)
        for l in range(9):
            w=weight[:,0]
            for _ in range(8):
                z=np.linalg.lstsq(A*w[:,None],b[:,l]*w,rcond=None)[0]
                w=np.sqrt(weight[:,0]/np.hypot(1,(A@z-b[:,l])/23))
            base[j,l]=z
    base[13:,:,2]=np.minimum(base[13:,:,2],-np.array([0,20,42,58,65,64,55,48,36]))
    base[:9,:,2]=np.maximum(base[:9,:,2],38)
    for j in range(21):
        a=base[j,0]
        if j<5:a[0]=np.median(uv[0,:5,0,0])+(j-2)*10
        if j>=13:a[:]=[(j-16.5)*10,125,-12]
        if 5<=j<13:a[2]+=(-1)**j*9
        a[1]+=4
        a[:]=a*max(1,1.11/norm(a/[94,119,107]))
    q=base[None].copy()
    for _ in range(65):
        q[:,:,1:-1]+=.09*np.diff(q,2,axis=2)
        q[:,:,1:]+=.09*(base[None,:,1:]-q[:,:,1:])
        collide(q,3.2,True)
    for _ in range(30):collide(q,3.2,True)
    delta=np.nan_to_num(uv-transform(R[:,:2],np.repeat(q,8,0)))
    limits=np.array([0,7,14,22,29,35,40,45,49])[None,None,:,None]
    shift=transform(R[:,:2].transpose(0,2,1),delta*limits/np.hypot(limits+.01,norm(delta)[...,None]))
    dest=q+periodic(shift,np.arange(0,360,3))
    x=np.repeat(q,120,axis=0)
    L=norm(np.diff(q,axis=2))[...,None]
    for n in range(235):
        x+=max(0,min(.043,(192-n)*.001))*(dest-x)
        x+=.31*(np.roll(x,1,0)+np.roll(x,-1,0)-2*x)
        d=np.diff(x,axis=2)
        diff=.46*d*(1-L/norm(d)[...,None])
        x[:,:,1:]-=diff;x[:,:,1:-1]+=diff[:,:,1:]
        collide(x,2.6,True)
    for _ in range(240):
        d=np.roll(x,-1,0)-x
        f=.44*d*np.maximum(0,1-.99/np.maximum(1e-9,norm(d)[...,None]))
        x+=f-np.roll(f,1,0)+.018*(np.roll(x,1,0)+np.roll(x,-1,0)-2*x)
        d=np.diff(x,axis=2)
        diff=.25*d*(1-L/norm(d)[...,None])
        x[:,:,1:]-=diff;x[:,:,1:-1]+=diff[:,:,1:]
        collide(x,2.55,True)
    for _ in range(80):
        # Diffuse localized changes in velocity, leaving low curvature regions intact.
        diff=np.roll(x,1,0)+np.roll(x,-1,0)-2*x
        x+=.28*diff*np.minimum(1,norm(diff)[...,None]/.08)
        collide(x,2.4,True)
    return x
import tempfile,ctypes as ct,subprocess
folder=tempfile.TemporaryDirectory()
lib=folder.name+'/contact.so'
subprocess.run(['c++','-std=c++17','-O3','-shared','-fPIC',str(home/'distance.cpp'),'-o',lib],check=True)
test=ct.CDLL(lib).check
test.argtypes=[ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_double,ct.c_int,ct.c_int,ct.c_void_p]
test.restype=None
def collide(x,pad=0,solve=False,mode=1,lifts=None):
    assert x.flags.c_contiguous and x.dtype==np.float64 and x.shape[1:]==(21,9,3)
    result=np.empty((len(x),3))
    if lifts is None:lifts=np.zeros((len(x),2))
    assert lifts.shape==(len(x),2) and lifts.dtype==np.float64 and lifts.flags.c_contiguous
    test(len(x),x.ctypes.data,result.ctypes.data,pad,solve,mode,lifts.ctypes.data)
    return result

if __name__=='__main__':
    g=fit();p=transform(R[:,:2],g[::15])
    print('err',np.nanmean(norm(p-uv)),np.nanmax(norm(p-uv)),collide(g).min(0),'step',norm(np.roll(g,1,0)-g).max())
    print('width',np.nanmax(norm(edge[:,:,0]-edge[:,:,1])))
    np.savez_compressed('core.npz',points=g,ids=names)
