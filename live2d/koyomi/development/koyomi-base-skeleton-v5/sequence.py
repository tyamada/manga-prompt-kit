from fit5 import *

def smooth(a,width):
    k=np.arange(-width,width+1)
    w=np.exp(-.5*(k/(width/2.7))**2)
    return np.tensordot(np.lib.stride_tricks.sliding_window_view(
        np.pad(a,((width,width),(0,0)),mode='edge'),2*width+1,axis=0),w/w.sum(),axes=1)

def interpolate(y,n=4):
    t=np.arange(n)[None,:,None]/n
    return np.vstack(((y[:-1,None]+t*(y[1:]-y[:-1])[:,None]).reshape(-1,len(axes)),y[-1:]))

def audit_path(y,correct,n=4):
    x=interpolate(y,n)
    result=[];issues={}
    for j in range(0,len(x),128):
        stats,bad=scan(x[j:j+128],correct)
        result.append(stats)
        for k,v in bad.items():
            issues.setdefault(k,np.zeros(len(x),bool))[j:j+len(v)]=v
    return {k:np.concatenate([a[k] for a in result]) for k in result[0]},issues

def correct_path(x,baseline=None,n=4):
    # Offline look-ahead: smooth correction ratios, not the joint coordinates.
    if baseline is None:baseline=solve(x)
    # If inward thigh motion forces the entire leg to stop, try less
    # adduction first. Preserve all unmodified motions.
    if not np.array_equal(x,baseline):
        target=x.copy()
        for s in sides:
            ix=[i for i,(k,a) in enumerate(axes) if k=='Hip'+s][1]
            target[:,ix]=np.maximum(target[:,ix],0)
        if not np.array_equal(target,x):
            alt=solve(target)
            if norm((alt-x).flatten())<1.05*norm((baseline-x).flatten()):baseline=alt
    gain=np.divide(baseline,x,out=np.ones_like(baseline),where=x!=0)
    gain=np.clip(smooth(gain,21),0,1)
    for attempt in range(16):
        y=x.copy() if not attempt and np.array_equal(x,baseline) else x*np.clip(smooth(gain,12),0,1)
        stats,issues=audit_path(y,True,n)
        if not issues:
            if np.array_equal(x,baseline) and attempt==0:return x,stats
            return y,stats
        reduce=np.zeros_like(y)
        for k,mask in issues.items():
            joints=affected(k)
            if k.startswith('pants') or k.startswith('sleeve') or k.startswith('shirt') or k.startswith('belt'):
                for part in k.split('/'):joints|=affected(part)
            if not joints.any() or attempt>=9:joints[:]=True
            indices=np.flatnonzero(mask)/n
            d=np.abs(np.arange(len(y))[:,None]-indices).min(1)
            # Cosine shoulder around each offending sample.
            ramp=.5+.5*np.cos(np.pi*np.clip((d-3)/26,0,1))
            reduce[:,joints]=np.maximum(reduce[:,joints],ramp[:,None])
        gain*=1-reduce*(.23 if attempt<9 else .46)
    raise ValueError('No verified trajectory; split or revise the requested motion')
