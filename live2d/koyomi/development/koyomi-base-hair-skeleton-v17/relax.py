from adjust import *
limits={0:2.62,3:1.091,7:2.65,8:2.37,11:2.44,16:2.67,19:2.54,20:1.88}
def solve(h,fast=False):
    libpath=tmp.name+'/relax.so'
    subprocess.run(['c++','-O3','-std=c++17','-shared','-fPIC','relax.cpp','-o',libpath],check=True)
    native=ct.CDLL(libpath)
    native.settle.restype=None
    y=np.ascontiguousarray(view[:,2])
    mod=build()
    u=np.arange(N)/N
    cases=[] if fast else [np.ones(N)]+[((1-np.cos(2*np.pi*c*u+a))/2)**(1 if c==1 else 1.4) for c in (1,2) for a in (0,np.pi)]
    for step in range(2 if fast else 4):
        w=h.copy()
        w[:,list(keys)]+=mod[:,:,None,None]
        v=[np.array([bend(r,g,m,False)[list(keys)] for r,g,m in zip(w,gs,rot(yaw,gs*pitch))]) for gs in cases]
        for j,a in enumerate(keys):
            if a not in limits:continue
            rows=np.stack([w[:,a],*[z[:,j] for z in v]],axis=1).reshape(N,-1,3)
            vel=np.roll(rows,-2,axis=0)-rows
            ix=np.argpartition(norm(vel),-8,axis=1)[:,-8:]
            vel=np.ascontiguousarray(vel[np.arange(N)[:,None],ix])
            d=np.zeros((N,3))
            native.settle(ptr(vel),ptr(y),ptr(d),N,8,ct.c_double(limits[a]))
            mod[:,j]+=d
    # Round sharp changes of direction while keeping each artwork sample pinned.
    def ease16(x):
        x=np.clip(x,0,1)
        return x*x*(3-2*x)
    for a,i in [(11,0),(11,540),(11,720),(19,0)]:
        j=list(keys).index(a)
        v=h[:,a]+mod[:,j,None,None]
        acc=v[i-2]+v[i+2]-2*v[i]
        delta=acc.reshape(-1,3)[norm(acc).argmax()]
        x=(np.arange(N)-i+720)%1440-720
        wt=ease16(abs(x)/2)*(1-ease16((abs(x)-2)/16))
        mod[:,j]-=wt[:,None]*delta*.075
    return mod
if __name__=='__main__':
    import sys
    q,l,h,p,t=prebalance()
    fast='fast' in sys.argv
    delta=solve(h,fast)
    np.savez_compressed('balance.npz',delta=delta,ids=list(keys))
    h[:,list(keys)]+=delta[:,:,None,None]
    diagnose(h,2,(0,1))
