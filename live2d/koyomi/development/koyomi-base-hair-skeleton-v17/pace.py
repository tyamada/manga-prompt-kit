from weave import *
def tune(h):
    so=tmp.name+'/pace.so'
    subprocess.run(['c++','-O3','-std=c++17','-shared','-fPIC','pace.cpp','-o',so],check=True)
    native=ct.CDLL(so)
    native.settle.restype=None
    mod=build()
    y=np.ascontiguousarray(view[:,2])
    u=np.arange(N)/N
    cases=[np.ones(N)]+[((1-np.cos(2*np.pi*c*u+a))/2)**(1 if c==1 else 1.4) for c in (1,2) for a in (0,np.pi)]
    for step in range(2):
        w=h.copy()
        w[:,list(keys)]+=mod[:,:,None,None]
        v=[np.array([bend(r,g,m)[list(keys)] for r,g,m in zip(w,gs,rot(yaw,gs*pitch))]) for gs in cases]
        for a,lim in [(8,2.39),(11,2.64),(19,2.64),(20,1.928)]:
            j=list(keys).index(a)
            rows=np.stack([w[:,a],*[z[:,j] for z in v]],axis=1).reshape(N,-1,3)
            vel=np.roll(rows,-2,axis=0)-rows
            # Keep directional velocity extremes to constrain the entire width.
            ix=np.argpartition(norm(vel),-8,axis=1)[:,-8:]
            vel=np.ascontiguousarray(vel[np.arange(N)[:,None],ix])
            d=np.zeros((N,3))
            native.settle(ptr(vel),ptr(y),ptr(d),N,8,ct.c_double(lim))
            mod[:,j]+=d
            print(a,round(norm(d).max(),2))
    # Maintain a depth gap between the tips through the half-turn.
    u=(np.arange(N)-712)/14
    mod[:,list(keys).index(19)]+=3.15*np.exp(-u**4)[:,None]*y
    # Ease the change in velocity near 179 degrees without moving either artwork key.
    phase=np.maximum(0,1-((np.arange(N)-716)/4)**2)**3
    mod[:,list(keys).index(19)]-=.24*phase[:,None]*y
    mod[:,list(keys).index(20)]+=smooth_track([(0,0,0),(570,0,0),(600,0,-.65),(714,0,-.65),(748,0,0)])[:,1,None]*y
    return mod
if __name__=='__main__':
    q,l,h,p,t=base_flow()
    d=tune(h)
    np.savez_compressed("weave.npz",d=d)
    h[:,list(keys)]+=d[:,:,None,None]
    skin=V[F]
    for g in [0,1]:
        m=rot(yaw,g*pitch)
        w=np.array([bend(h[i],g,m[i]) for i in range(0,N,2)])
        for a,b in pairs:
            ix=ranges([contact(sheet(r[a]),sheet(r[b]) if b<21 else skin) for r in w])
            if ix:print(g,a,b,[(i*2,j*2) for i,j in ix][:9])
        for a in keys:
            s=norm(np.roll(w[:,a],-1,0)-w[:,a]).max((1,2))
            print(a,round(s.max(),3),[(i*2,j*2) for i,j in ranges(s>{8:2.415,20:1.966}.get(a,2.733))])
