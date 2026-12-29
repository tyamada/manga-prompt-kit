from model import *
q,L,h,p=fresh()
measurements=[['lift','locks_with_cloth_contact','contact_frames_summed','max_step','max_second']]
for k in range(41):
    g=np.full(N,k/40)
    m=rot(yaw,pitch*g)
    a,r=posed(q,h,g,m,angles20(g,tab))
    short_swing(a,r,g)
    a,r=solve_motion(q,a,r,L,m,g)
    x=transform(m,r)
    tri=np.ascontiguousarray(np.stack([sheet(z) for z in x.reshape(-1,33,3,3)]))
    ids=np.full(len(tri),-1,np.int32)
    cloth=np.ascontiguousarray(body(48*k/40))
    lib.scan(ptr(tri),len(tri),128,ptr(cloth),len(cloth),ptr(ids))
    counts=(ids.reshape(-1,21)>=0).sum(0)
    d=a[::2]-np.roll(a[::2],1,0)
    measurements.append([k/40,' '.join(np.array(names)[counts>0]),int(counts.sum()),norm(d).max(),norm(d-np.roll(d,1,0)).max()])
    if counts.any():print(k,counts,flush=True)
write('shoulders.csv',measurements)
