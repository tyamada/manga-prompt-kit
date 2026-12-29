from route import *
limits={11:2.45,0:2.64,1:2.63,2:2.61,3:1.094,4:2.63,7:2.66,8:2.38,19:2.565,20:1.902}
def resolve(h):
    libpath=tmp.name+'/limit.so'
    subprocess.run(['c++','-O3','-std=c++17','-shared','-fPIC','relax.cpp','-o',libpath],check=True)
    native=ct.CDLL(libpath)
    native.settle.restype=None
    y=np.ascontiguousarray(view[:,2])
    mod=offsets()
    for i in range(0,N,180):
        mod[i]=np.outer(mod[i]@y[i],y[i])
    lift=np.array([bend(r,1,m) for r,m in zip(h,raised)])
    poses=[h,lift]
    for c,a in [(1,np.pi),(2,0),(2,np.pi),(1,0)]:
        g=((1-np.cos(c*2*np.pi*np.arange(N)/N+a))/2)**(1 if c==1 else 1.4)
        poses.append(np.array([bend(r,b,m) for r,b,m in zip(h,g,rot(yaw,g*pitch))]))
    for a in tracks:
        for step in range(5 if a==20 else 3):
            rows=(np.stack([r[:,a] for r in poses],1)+mod[:,a,None,None,None]).reshape(N,-1,3)
            vel=np.roll(rows,-2,axis=0)-rows
            ix=np.argpartition(norm(vel),-6,axis=1)[:,-6:]
            vel=np.ascontiguousarray(vel[np.arange(N)[:,None],ix])
            d=np.zeros((N,3))
            native.settle(ptr(vel),ptr(y),ptr(d),N,6,ct.c_double(limits[a]))
            mod[:,a]+=d
    return finish17(h,mod)
def finish17(h,mod):
    def taper(f,width):
        x=np.clip(1-abs(np.arange(N)-f)/width,0,1)
        return (x*x*(3-2*x))[:,None]
    mod[:,19]-=5.9*taper(180,145)*view[180,2]
    mod[:,19]-=3*taper(290,45)*view[290,2]
    for a,i in [(20,180),(11,720)]:
        v=h[:,a]+mod[:,a,None,None]
        acc=v[i-2]+v[i+2]-2*v[i]
        mod[:,a]-=.026*acc.reshape(-1,3)[norm(acc).argmax()]*(taper(i,14)-taper(i,2))
    mod[:,19]-=2.35*np.where(np.arange(N)[:,None]<1116,taper(1116,36),taper(1116,144))*view[1116,0]
    mod[:,19]-=1.05*taper(1260,105)*view[1260,2]
    for a,f,width,amount in [(11,747,8,-.29),(8,869,30,.42),(7,779,49,1.01)]:
        mod[:,a]+=amount*(np.where(np.arange(N)[:,None]<f,taper(f,99),taper(f,width)) if a==8 else taper(f,width))*view[f,0]
    return mod
if __name__=='__main__':
    q,l,h,p,t=load_scene()
    d=resolve(h)
    np.savez_compressed('route.npz',d=d)
    report(h+d[:,:,None,None],1)
    v=np.array([bend(r,1,m) for r,m in zip(h,raised)])
    report(v+d[:,:,None,None],1)
