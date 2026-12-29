from fit20 import *
def posed(q,h,g,m,angle):
    # Swing the lower links out from the collar, around the fourth node.
    a=q.copy();r=h.copy()
    pivot=a[:,9:,3]
    v=np.mean(a[:,9:,5:],2)*[1,0,1]
    u=normalized(v)
    theta=angle[...,None,None]
    c=np.cos(theta);s=np.sin(theta)
    def turn(x):
        d=x-pivot[:,:,None]
        radius=(d*u[:,:,None]).sum(-1,keepdims=True)
        y=d[...,1:2]
        return x+u[:,:,None]*(radius*(c-1)-y*s)+[0,1,0]*(y*(c-1)+radius*s)
    a[:,9:,3:]=turn(a[:,9:,3:])
    r[:,9:,12:]=turn(r[:,9:,12:].reshape(len(q),12,-1,3)).reshape(len(q),12,21,3,3)
    r[:,:,:,1]=spine(a)
    return a,r
def fresh():
    q,L,h,p,t=load_scene()
    for i in range(0,N,180):
        for k in (-1,1):
            h[i+2*k,:,:,::2]-=.008*(h[i,:,:,::2]+h[i+4*k,:,:,::2]-2*h[i+2*k,:,:,::2])
    s=np.load('tuned.npy')
    return q+s[:,:,None],L,h+s[:,:,None,None],p
