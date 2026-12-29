from ease import *
def guard(r,m,g):
    x=transform(m,r[:,[5,*range(9,21)],12:])
    a,b,c,d=x[:,:,:-1,:-1],x[:,:,1:,:-1],x[:,:,:-1,1:],x[:,:,1:,1:]
    tri=np.ascontiguousarray(np.stack([a,b,c,b,d,c],-2))
    hits=np.zeros((N,13),np.int32)
    coat=np.ascontiguousarray(body(0));lifts=np.ascontiguousarray(g,dtype=float)
    lib.watch(ptr(tri),N,13,80,ptr(coat),len(coat),ptr(lifts),ptr(hits))
    return hits
def cushion(b,y,L,m,g):
    ids=[5,*range(9,21)]
    # Smooth only the high-frequency residual of the final joint path.
    end=b[:,ids,-1]
    error=smooth(end.reshape(N,-1),15).reshape(end.shape)-end
    full=np.zeros_like(b)
    full[:,ids,4:]=error[:,:,None]*np.array([.1,.23,.42,.72,1])[None,None,:,None]
    v=np.ones((N,13))*(1-np.exp(-10*smooth(g[:,None],38)))
    for i in range(6):
        c=b.copy();c[:,ids]+=v[:,:,None,None]*full[:,ids]
        goal=c[:,ids,-1].copy()
        # Reach the target from the distal end, then re-anchor at the pivot.
        u=c[:,ids]
        for _ in range(7):
            u[:,:,-1]=goal
            for k in range(7,3,-1):
                u[:,:,k]=u[:,:,k+1]+normalized(u[:,:,k]-u[:,:,k+1])*L[None,ids,k,None]
            for k in range(3,8):
                u[:,:,k+1]=u[:,:,k]+normalized(u[:,:,k+1]-u[:,:,k])*L[None,ids,k,None]
        c[:,ids]=u
        z=shift(b,y,c)
        mask=guard(z,m,g)
        if not mask.any():return soften(c,z,L,m,g)
        for j in range(13):
            bad=np.where(mask[:,j])[0]
            if not len(bad):continue
            d=abs((np.arange(N)[:,None]-bad+720)%N-720).min(1)
            v[:,j]*=1-np.exp(-.5*(np.maximum(d-8,0)/33)**2)
    return b,y
def soften(c,z,L,m,g):
    # Dampen fast curvature changes with common subpixel translations.
    x=c[:,:,-1]
    d=smooth(x.reshape(N,-1),4.5).reshape(x.shape)-x
    d[:,:5]=0;d[:,6:9]=0
    gain=np.broadcast_to(1-np.exp(-12*smooth(g[:,None],30)),(N,21)).copy()
    for _ in range(8):
        delta=gain[:,:,None]*d
        test=z+delta[:,:,None,None]
        bad=guard(test,m,g)
        if not bad.any():
            for j in [5,*range(9,21)]:
                sel=np.where(frames_contact(test[:,j])>=0)[0]
                if len(sel):
                    dist=abs((np.arange(N)[:,None]-sel+720)%N-720).min(1)
                    delta[:,j]*=(1-np.exp(-.5*(dist/19)**2))[:,None]
                    if (frames_contact(z[:,j]+delta[:,j,None,None])>=0).any():delta[:,j]=0
            return c+delta[:,:,None],z+delta[:,:,None,None]
        for j,n in enumerate([5,*range(9,21)]):
            sel=np.where(bad[:,j])[0]
            if len(sel):
                dist=abs((np.arange(N)[:,None]-sel+720)%N-720).min(1)
                gain[:,n]*=1-np.exp(-.5*(dist/14)**2)
    return c,z
def solve_motion(q,a,r,L,m,g):
    if not np.any(g):return a,r
    target=relax(q,a,L,.15,34)
    ids=[5,*range(9,21)]
    weight=np.zeros((N,21))
    weight[:,ids]=1-np.exp(-7*smooth(g[:,None],32))
    for it in range(8):
        b=enforce(a+weight[:,:,None,None]*(target-a),L)
        y=shift(a,r,b)
        bad=guard(y,m,g)
        if not np.any(bad):
            c,z=limit(*cushion(b,y,L,m,g),m,g)
            # Exclude locks with no shoulder response in this cycle.
            idle=norm(a-q).max((0,2))<1e-8
            c[:,idle]=a[:,idle]
            z[:,idle]=r[:,idle]
            return c,z
        for j,n in enumerate(ids):
            sel=np.where(bad[:,j])[0]
            if not len(sel):continue
            dist=np.min(abs((np.arange(N)[:,None]-sel+720)%N-720),axis=1)
            weight[:,n]*=1-min(.48+it*.14,1)*smooth(np.exp(-.5*(np.maximum(dist-12,0)/52)**2)[:,None],10)[:,0]
    raise ValueError('coat')
def limit(a,r,m,g):
    for _ in range(24):
        x=a[:,:,-1]
        diff=np.roll(x,-2,0)-2*x+np.roll(x,2,0)
        peak=norm(diff[::2])
        if peak.max()<=.129:break
        move=np.zeros_like(x)
        for j in np.where(peak.max(0)>.129)[0]:
            i=2*peak[:,j].argmax()
            distance=((np.arange(N)-i+720)%N-720)
            weight=np.exp(-.5*(distance/6)**2)
            move[:,j]=weight[:,None]*diff[i,j]*((1-.125/norm(diff[i,j]))/.108)
        test=r+move[:,:,None,None]
        if guard(test,m,g).any():break
        if any((frames_contact(test[:,j])>=0).any() for j in np.where(peak.max(0)>.129)[0]):break
        r=test;a=a+move[:,:,None]
    return a,r
