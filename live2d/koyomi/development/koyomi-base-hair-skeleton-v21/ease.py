from aux import *
def stats21(x):
    d=x[::2]-np.roll(x[::2],1,0)
    return norm(d).max(0),norm(d-np.roll(d,1,0)).max(0)
def relax(q,a,L,amount=.19,radius=23):
    u=a[:,5:,3:].copy()
    # Root, fixed links and desired path of the tips are simultaneous constraints.
    w=np.array([0.,.16,.43,.67,.9,1.])[None,None,:,None]
    goal=u+(q[:,5:,3:]-u)*amount*w
    target=goal+smooth(goal.reshape(N,-1),radius).reshape(goal.shape)*w-goal*w
    x=goal.copy()
    for it in range(25):
        f=target-x
        for k in range(4,-1,-1):
            diff=x[:,:,k+1]-x[:,:,k]
            direction=normalized(diff)
            residual=f[:,:,k+1]
            theta=np.sum(residual*direction,axis=-1,keepdims=True)
            f[:,:,k]+=theta*direction*.8
        x+=.28*f*w
        for k in range(5):
            x[:,:,k+1]=x[:,:,k]+normalized(x[:,:,k+1]-x[:,:,k])*L[None,5:,k+3,None]
    out=a.copy();out[:,5:,3:]=x
    return out
def shift(a,r,b):
    return r+(spine(b)-spine(a))[:,:,:,None]
