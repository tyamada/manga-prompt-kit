from dress import *
def build(h):
    changes=np.zeros((N,4,33,3))
    for j,keys in enumerate([
        [(0,0,0),(36,-26,-3),(65,-28,4),(115,-24,17),(150,-15,20),(180,0,12),(230,0,6),(295,0,7),(360,0,0),(420,0,14),(450,0,20),(458,-2,17),(480,-6,7),(540,0,0),(720,0,0),(900,0,0),(1080,0,0),(1260,0,0)],
        [(0,0,13),(130,0,14),(225,0,10),(360,0,6),(392,-15,4),(422,-16,-4),(462,-6,-5),(540,0,-9),(577,14,-12),(606,14,4),(645,0,5),(720,0,0),(780,-14,0),(835,-15,-7),(865,-8,-8),(900,0,-10),(1000,0,-16),(1080,0,-16),(1190,0,-12),(1260,0,-9),(1308,-19,-6),(1340,-19,7),(1360,-19,16)] ]):
        changes[:,j]=np.einsum('ij,ijk->ik',smooth_track(keys),view[:,[0,2]])[:,None]
    for j in (2,3):
        d=interpolate_dir(np.array([1,1,1,1,-1,-1,-1,-1 if j==2 else 1]))
        if j==3:
            f=np.arange(N)
            u=np.clip((f-1080)/180,0,1)
            v=u+.03*np.sin(2*np.pi*u)
            a=-3*np.pi/4*((3-2*v)*v*v-(3-2*u)*u*u)
            x,z=d[:,0].copy(),d[:,2].copy()
            d[:,0]=x*np.cos(a)+z*np.sin(a)
            d[:,2]=z*np.cos(a)-x*np.sin(a)
        need=clearance(h[:,9+j],d)
        print('need',need.max(),need.argmax()//33)
        changes[:,j]=spread(spread(need,1.,1,False),36)[:,:,None]*d[:,None]
    return changes
if __name__=='__main__':
    q,l,h,patch,t=raw_scene()
    mods=build(h)
    np.savez_compressed('layers.npz',mods=mods)
    h[:,[6,8,11,12]]+=mods[:,:,:,None]
    for a,b in [(6,1),(8,7),(6,21),(8,19),(11,21),(12,21)]:
        v=h[::2,a]
        print(a,[(round(float(r.max()),4),np.unravel_index(r.argmax(),r.shape)[0]*2) for r in [norm(np.diff(np.concatenate([v,v[:k]]),k,axis=0)) for k in [1,2]]])
        print(ranges([contact(sheet(r[a]),sheet(r[b]) if b<21 else V[F]) for r in h])[:12])
