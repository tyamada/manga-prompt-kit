from geometry import *
grid=np.load(home/'core.npz')['points']
keys=transform(R,grid[::15])
def densify(x):
    i=np.minimum(np.arange(33)//4,7)
    f=(np.arange(33)/4-i)[:,None]
    return x[:,:,i]*(1-f)+x[:,:,i+1]*f
offset=np.nan_to_num(uv-keys[...,:2])
boundary=edge-densify(keys)[...,:2][:,:,None]
for j in range(21):
    for i in np.flatnonzero(~visible[:,j]):
        # extrapolate a narrow outline for occluded keys, relative to their own spine
        v=np.flatnonzero(visible[:,j])
        w=v[np.argmin(np.minimum(abs(v-i),8-abs(v-i)))]
        boundary[i,j]=edge[w,j]-edge[w,j].mean(0)
def trials():
    t=np.arange(721)/120
    def s(a,b):
        x=np.clip((t-a)/(b-a),0,1)
        return x**3*(10+x*(-15+6*x))
    zero=t*0
    yield 'turn',t*60,zero,zero,zero
    y=68*(s(.1,1.3)-2*s(1.3,3.2)+s(3.2,4.7))
    p=35*s(.15,1.4)-68*s(1.4,3.2)+33*s(3.2,4.9)
    lift=s(.1,1.1)-s(3.6,4.9)
    yield 'normal',y,p,zero,zero
    yield 'right',y,p,lift*32,zero
    yield 'left',-y,p,zero,lift*32
    yield 'both',y,p,48*lift,48*lift
    yield 'brake',58*(s(.35,.75)-2*s(.75,1.35)+s(1.35,1.8)),32*(s(.5,1)-s(1,1.5)),zero,zero
def simulate(y,p,right,left):
    lifts=np.column_stack([right,left])
    m=rot(y,p)
    rest=periodic(grid,y)
    a=np.gradient(np.gradient(np.stack([y,p],1),axis=0),axis=0)*14400
    rate=np.repeat([24.,20.,14.,16.],[5,4,4,8])[:,None]
    state=np.zeros((21,2));velocity=state.copy();history=[]
    for force in a:
        velocity-= (.48*force+1.5*rate*velocity+rate**2*state)/120
        state+=velocity/120
        history.append(9*np.tanh(state/9))
    swing=np.array(history)[...,None]*np.linspace(0,1,9)**2
    q=np.einsum('fknij,fknj->fkni',rot(swing[:,:,0],swing[:,:,1]),rest)
    x=transform(m,q).copy()
    lengths=norm(np.diff(rest,axis=2))[...,None]
    # Approach the shoulder from above, avoiding sudden switches between near/far solutions.
    h=x[...,1].copy()
    side=np.clip((x[:,:,-1,0]+80)/160,0,1)
    roof0=-155+right[:,None]*(1-side)+left[:,None]*side
    dy=6*np.logaddexp(0,(roof0-h.min(2))/6)
    dy*=1-np.exp(-((p/12)**2+((right+left)/16)**2))[:,None]
    ray=x[:,:,4:5,[0,2]]
    ray=ray/np.maximum(1,norm(ray)[...,None])
    w=np.array([0,0,0,.05,.16,.31,.5,.73,1])
    x[...,1]+=dy[...,None]*w
    x[...,[0,2]]+=ray*(dy[...,None]*w*1.15)[...,None]
    x0=transform(m,q)
    for it in range(32):
        for _ in range(2):
            correction=x-x0
            x[1:-1]+=.31*(correction[:-2]+correction[2:]-2*correction[1:-1])
        if it<22:
            x[:,:,1:-1]+=.095*np.diff(x-x0,2,axis=2)
        for _ in range(4):
            d=np.diff(x,axis=2);e=.47*d*(1-lengths/norm(d)[...,None])
            x[:,:,1:]-=e;x[:,:,1:-1]+=e[:,:,1:]
        u=transform(m.transpose(0,2,1),x).copy()
        collide(u,1.5,True)
        x=transform(m,u).copy()
        collide(x,1.5,True,2,lifts)
    for _ in range(16):
        error=x-x0
        x[1:-1]+=.3*(error[:-2]+error[2:]-2*error[1:-1])
        d=np.diff(x,axis=2);e=.18*d*(1-lengths/norm(d)[...,None])
        x[:,:,1:]-=e;x[:,:,1:-1]+=e[:,:,1:]
        u=transform(m.transpose(0,2,1),x).copy()
        collide(u,1.2,True)
        x=transform(m,u).copy()
        collide(x,1.2,True,2,lifts)
    for _ in range(6):
        for j in range(4):
            d=np.diff(x,axis=2);e=.46*d*(1-lengths/norm(d)[...,None])
            x[:,:,1:]-=e;x[:,:,1:-1]+=e[:,:,1:]
        u=transform(m.transpose(0,2,1),x).copy()
        collide(u,1,True)
        x=transform(m,u).copy()
        collide(x,1,True,2,lifts)
    head=collide(transform(m.transpose(0,2,1),x).copy())[:,0]
    clearance=collide(x,0,False,2,lifts)[:,1:]
    # Bind actual rendered boundaries and the annotated stroke to the moving spine.
    def skin(axis,off):
        uvw=np.zeros_like(axis)
        uvw[...,:2]=periodic(off,y)
        return axis+transform(rot(y*0,p),uvw)
    stroke=skin(x,offset)
    band=skin(np.repeat(densify(x)[:,:,None],2,axis=2),boundary)
    # Smooth the skin displacement along the strand, never smooth the authored rest outline.
    displacement=densify(x-x0)
    filtered=displacement.copy()
    for _ in range(22):
        filtered[:,:,1:-1]+=.28*np.diff(filtered,2,axis=2)
    band+=(filtered-displacement)[:,:,None]
    stroke+=(filtered-displacement)[:,:,::4]
    # A conservative screen-space roof over each projected capsule. Includes 1.25 px ink.
    # Every triangle is inside its strand's horizontal bounds.
    xy=band[...,0]
    def roof(d):
        t=np.clip((d+40)/35,0,1)
        return t*t*(3-2*t)
    bh=np.maximum(right[:,None]*roof(-xy.min((2,3))),left[:,None]*roof(xy.max((2,3))))-162
    low=band[...,1].min((2,3))
    before=low-bh-.625
    lift=np.maximum(0,2-before)
    for _ in range(9):
        lift[1:-1]=.25*(lift[:-2]+2*lift[1:-1]+lift[2:])
    lift=np.maximum(lift,1-before)
    # Distribute motion by height. Preserve the top and avoid clipping at the contact line.
    for surface,extra in [(band,2),(stroke,1)]:
        h=surface[...,1]
        shape=low.shape+(1,)*extra
        h+=lift.reshape(shape)*np.clip((55-h)/np.maximum(1,55-low).reshape(shape),0,1)
    after=band[...,1].min((2,3))-bh-.625
    return x,stroke,band,np.column_stack([head,clearance,before.min(1),after.min(1)]),before
if __name__=='__main__':
    for k,*args in trials():
        x,s,b,r,w=simulate(*args)
        print(k,r.min(0),(r[:,3]<0).sum(),*[norm(np.diff(z,2,axis=0)).max() for z in [x,s,b]],flush=True)
