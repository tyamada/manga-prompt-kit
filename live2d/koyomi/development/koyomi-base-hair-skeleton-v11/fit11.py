from layout import *
def interpolate_dir(signs):
    phase=np.unwrap(np.arctan2(signs*R[:,2,0],signs*R[:,2,2]))
    i=np.arange(N)//180
    t=np.arange(N)%180/180.
    a=phase[i]+(3-2*t)*t**2*((phase[(i+1)%8]-phase[i]+np.pi)%(2*np.pi)-np.pi)
    return np.stack([np.sin(a),a*0,np.cos(a)],1)
def outside(h,d):
    need=clearance(h,d)
    print('raw max',need.max(),np.unravel_index(need.argmax(),need.shape))
    mag=spread(spread(need,.8,1,False),10)
    if d[0,2]>0:
        slow=spread(spread(need,.8,1,False),25)
        blend=np.exp(-((np.arange(N)-740)/108)**4)
        mag+=blend[:,None]*(slow-mag)
    return mag[...,None]*d[:,None]
def contact(a,b):
    z=forbidden(a,b)
    return bool(len(z) and np.any((z[:,0]<1e-7)&(z[:,1]>-1e-7)))
def ranges(mask):
    ix=np.where(mask)[0]
    return [(int(v[0]),int(v[-1])) for v in np.split(ix,np.where(np.diff(ix)>1)[0]+1) if len(v)]
def new(q,h,patch):
    mods=np.zeros((N,6,33,3))
    key=[1,7,9,16,17,18]
    for j,(a,target,sign) in enumerate([(1,0,1),(7,19,-1)]):
        bound=[]
        for i,m in enumerate(view):
            lo,hi=span(sheet(h[i,a]@m.T),sheet(h[i,target]@m.T))
            bound.append(0 if j and (lo>0 or hi<0) else max(0,(hi if sign>0 else -lo)+1))
        mods[:,j]=sign*spread(np.array(bound),14)[:,None,None]*view[:,None,2]
    for j,sign in [(2,[1,-1,-1,-1,-1,1,1,1]),(3,[-1,-1,-1,1,1,1,1,-1])]:
        mods[:,j]=outside(h[:,key[j]],interpolate_dir(np.array(sign)))
    # Keep the depth order of B5/B6 as B4 clears the crown near 315 degrees.
    dz=smooth_track([(0,0,-19),(165,0,0),(1137,0,0),(1268,0,-31),(1310,0,-31),(1375,0,-25)])[:,1]
    mods[:,4:]=dz[:,None,None,None]*view[:,None,None,2]*np.clip((24-np.arange(33))/7,0,1)[None,None,:,None]
    blend=np.clip((np.arange(N)-1060)/122,0,1)
    earlier=-30*blend*blend*(3-2*blend)
    w=np.clip((np.arange(N)-1250)/38,0,1)
    diff=np.where((np.arange(N)>950)&(np.arange(N)<1288),(earlier-dz)*(1-w*w*(3-2*w)),0)
    mods[:,4]+=diff[:,None,None]*view[:,None,2]*np.clip((24-np.arange(33))/7,0,1)[None,:,None]
    h[:,key]+=mods[:,:,:,None]
    for idx,(k,n,e) in enumerate(extras):
        if n!=16:continue
        m=R[k]
        v=patch[idx]
        if k==7:
            v-=60*(1-(lambda x:x*x*(3-2*x))(np.clip((np.arange(33)-10)/12,0,1)))[:,None,None]*m[2]
        need=clearance(v[None],(1 if k in (4,6) else -1)*m[None,2])
        v+=spread(need,1,1,False)[0,:,None,None]*(1 if k in (4,6) else -1)*m[2]
        if k==7:v-=(18+54*np.clip((np.arange(33)-20)/10,0,1)[:,None,None])*m[2]
        print('extra',k,need.max(),gap(v).min(),contact(sheet(v),sheet(h[k*180,18])))
    return mods
if __name__=='__main__':
    q,l,h,patch,t=initial()
    mods=new(q,h,patch)
    for j,n in enumerate([1,7,9,16,17,18]):
        v=h[::2,n]
        print(n,'max movement',norm(mods[:,j]).max(),norm(np.roll(v,-1,0)-v).max(),norm(np.roll(v,1,0)+np.roll(v,-1,0)-2*v).max(),'head gap',gap(v).min())
    for a,b in [(1,0),(7,19),(9,0),(16,18),(17,18),(18,19)]:
        print(a,b,ranges([contact(sheet(r[a]),sheet(r[b])) for r in h]))
    np.savez_compressed('fit.npz',mods=mods,panels=patch)
