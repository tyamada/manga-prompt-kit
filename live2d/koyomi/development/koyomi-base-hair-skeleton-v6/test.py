from stabilize import *
import tempfile,subprocess,ctypes as ct
tmp=tempfile.TemporaryDirectory()
so=tmp.name+'/test.so'
subprocess.run(['c++','-shared','-std=c++17','-O3','-fPIC','narrow.cpp','-o',so],check=True)
lib=ct.CDLL(so)
P,I,D=ct.c_void_p,ct.c_int,ct.c_double
lib.certify.argtypes=[P,I,I,D,D,P];lib.certify.restype=None
lib.intersections.argtypes=[P,I,P,I,I]
def cuts(t,c,selftest=False):
    assert t.flags.c_contiguous and c.flags.c_contiguous
    return lib.intersections(t.ctypes.data,len(t),c.ctypes.data,len(c),int(selftest))
def certify(b):
    checks=np.empty((21,3))
    for j,r in enumerate(b):
        assert r.flags.c_contiguous
        lib.certify(r.ctypes.data,*r.shape[:2],radius[j,0]-3.3,height[j,0]-1.16,checks[j].ctypes.data)
    return checks

lib.clothTest.argtypes=[P,I,I,P,I,P];lib.clothTest.restype=None
def inspect(b,c):
    assert c.flags.c_contiguous and b.flags.c_contiguous and c[:,:,1].max()<-5
    out=np.empty((21,4))
    lib.clothTest(b.ctypes.data,*b.shape[1:3],c.ctypes.data,len(c),out.ctypes.data)
    return out
def scene(t,r,l,v,mat):
    return np.concatenate([triangles(x) for x in clothes(t,r,l,v)])@mat
def evaluate(k,y,p,r,l,v):
    h,a,w=stations(y,p);mat=rot(y,p)
    before=[];after=[];cert=[];raw=[]
    for i in range(len(y)):
        c=scene(i/120,r[i],l[i],v[i],mat[i])
        b=strip(h[i],a[i],w[i])
        before.append(inspect(b,c))
        raw.append([cuts(triangles(s),c[:0],True) for s in initial(h[i],a[i],w[i])])
    before=np.array(before);raw=np.array(raw)
    required=before[:,:,1]
    original=a
    for iteration in range(4):
        span=32
        layers=np.pad(required,((span,span),(0,0)),mode='edge')
        f=np.max(np.lib.stride_tricks.sliding_window_view(layers,2*span+1,axis=0),axis=-1)
        kernel=np.hanning(2*span+3)[1:-1];kernel/=kernel.sum()
        f=np.stack([np.convolve(np.pad(v,span,mode='edge'),kernel,mode='valid') for v in f.T],1)
        f*=1.011
        taper=np.clip(np.minimum(np.arange(len(y)),np.arange(len(y))[::-1])/16,0,1)
        f=np.maximum(f*(taper*taper*(3-2*taper))[:,None],required)
        a=restore(h,original,f)
        after=[];cert=[]
        for i in range(len(y)):
            c=scene(i/120,r[i],l[i],v[i],mat[i])
            b=strip(h[i],a[i],w[i])
            b[...,1]-=np.minimum(b[...,1],0)*f[i,:,None,None]
            after.append(inspect(b,c));cert.append(certify(b))
        more=np.array(after)[:,:,1]*(1-f)
        if more.max()<.00001:break
        required=np.maximum(required,np.where(more>0,f+more+.003,0))
    after=np.array(after);cert=np.array(cert)
    x=xyz(h,a)
    x[...,1]-=np.minimum(x[...,1],0)*f[...,None]
    total=norm(np.diff(x,axis=2)).sum(2);print('length ratio',np.max(total.max(0)/total.min(0)), 'v',norm(np.diff(x,axis=0)).max());print(k,'raw self',np.count_nonzero(raw.sum(1)),'cloth',np.count_nonzero(before[:,:,0].sum(1)),np.count_nonzero(after[:,:,0]),'lift',f.max(),'checks',cert.min((0,1)),'acc',norm(np.diff(x,2,axis=0)).max(),flush=True)
    return dict(h=h,a=a,before=before,after=after,cert=cert,raw=raw,f=f)
if __name__=='__main__':
    import sys
    for k,*args in tests():
        if len(sys.argv)>1 and k not in sys.argv[1:]:continue
        record=evaluate(k,*args)
        np.savez_compressed(k+'.npz',**record)
