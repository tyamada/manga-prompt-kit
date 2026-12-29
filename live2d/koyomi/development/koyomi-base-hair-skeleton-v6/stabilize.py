from mesh import *
def filter_time(values,n):
    for _ in range(n):values[1:-1]+=.32*(values[:-2]+values[2:]-2*values[1:-1])
    return values
def restore(h,a,f):
    # In the free lower half curl along the shell instead of shortening the strand.
    # Keep the attachment and the uppermost part untouched.
    if not f.any():return a
    active=np.flatnonzero(f.max(0)>0)
    base=a[:,active];target=norm(np.diff(xyz(h,a),axis=2)).sum(2)[:,active]
    y=h[:,active];r=section(h)[:,active]
    raised=y-f[:,active,None]*np.minimum(y,0)
    theta=base.copy()
    gain=np.array([0,0,.15,.38,.6,.7,.75,.85,1])
    for _ in range(22):
        sn,cs=np.sin(theta),np.cos(theta)
        d=np.diff(np.stack([r*sn,raised,r*cs],-1),axis=2)
        lengths=norm(d)
        delta=d/lengths[...,None]
        grad=np.zeros_like(theta)
        for j,tangent in [(0,cs),(2,-sn)]:
            grad[:,:,1:]+=delta[...,j]*tangent[:,:,1:]
            grad[:,:,:-1]-=delta[...,j]*tangent[:,:,:-1]
        # Project a scalar length constraint on the angular degrees of freedom.
        update=grad*gain*(target-lengths.sum(2))[...,None]/(np.sum(grad**2*gain*r,axis=2,keepdims=True)+3)
        theta+=.62*np.clip(update,-.12,.12)
        theta=base+filter_time(theta-base,5)
    result=a.copy()
    result[:,active]=base+filter_time(theta-base,64)
    return result
