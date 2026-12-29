from surface import *
import ctypes as ct,subprocess,tempfile,csv
tmp=tempfile.TemporaryDirectory()
so=tmp.name+'/contact.so'
subprocess.run(['c++','-std=c++17','-O3','-shared','-fPIC','contact.cpp','-o',so],check=True)
lib=ct.CDLL(so)
def ptr(x):
    assert x.flags.c_contiguous
    return ct.c_void_p(x.ctypes.data)
lib.detect.restype=None
def sheet(m):
    a=m[:-1,:-1];b=m[1:,:-1];c=m[:-1,1:];d=m[1:,1:]
    return np.stack([a,b,c,b,d,c],axis=-2).reshape(-1,3,3)
def body(lift):
    # Shoulder pads and collar envelope in world coordinates.
    a,t=np.meshgrid(np.linspace(0,2*np.pi,33),np.linspace(0,np.pi,15))
    surfaces=[]
    for sign in [-1,1]:
        surfaces.append(np.stack([sign*(101+65*np.cos(t)),-207+lift+42*np.sin(t)*np.cos(a),52*np.sin(t)*np.sin(a)],-1))
    surfaces.append(np.stack([(36+9*t)*np.cos(a),-147-13*t+.31*lift,(40+8*t)*np.sin(a)],-1))
    return np.concatenate(list(map(sheet,surfaces)))
def ribbon_data():
    offset=[]
    for j in range(21):
        i=np.where(visible[:,j])[0]
        center=uv[i,j]
        b=np.arange(33)/4
        a=b.astype(int).clip(0,7)
        mid=center[:,a]+(b-a)[None,:,None]*np.diff(center,axis=1)[:,a]
        # Interpolate signed artwork offsets in image space, including hidden views.
        raw=edge[i,j]-mid[:,None]
        k=np.arange(720)
        off=np.stack([np.interp(k,i*90,col,period=720) for col in raw.reshape(len(i),-1).T],1)
        offset.append(off.reshape(720,2,33,2))
    return np.stack(offset,1)
def bands(x,angle,delta):
    b=np.arange(33)/4
    a=b.astype(int).clip(0,7)
    center=x[:,a]+(b-a)[None,:,None]*np.diff(x,axis=1)[:,a]
    outer=center[:,None]+delta@rot(angle)[:2]
    side=normalized(outer[:,0]-outer[:,1])
    side[:,0]=side[:,1];side[:,-1]=side[:,-2]
    return np.stack([outer[:,0]+.625*side,outer.mean(1),outer[:,1]-.625*side],2)
def support(root):
    p=V[F[3960]].mean(0)
    u=normalized(root-p)
    bend=normalized(np.array([0.,1.,0.])-u*u[1])
    return np.array([p,(p+root)/2+bend*np.sqrt(39**2-norm(root-p)**2/4),root])
def hits(hair,skin,coat):
    group=[*hair,skin,coat]
    pts=np.ascontiguousarray(np.concatenate(group),dtype='d')
    start=np.cumsum([0]+list(map(len,group)),dtype=np.int32)
    out=np.full((21,23,2),-1,np.int32)
    lib.detect(ptr(pts),ptr(start),23,ptr(out))
    return out
def write(filename,rows):
    with open(filename,'w') as fp:csv.writer(fp,lineterminator='\n').writerows(rows)
def export(name,x,faces):
    with open(name+'.obj','w') as f:
        for p in x:f.write('v %.10f %.10f %.10f\n'%tuple(p))
        for face in faces:f.write('f %d %d %d\n'%tuple(face+1))
