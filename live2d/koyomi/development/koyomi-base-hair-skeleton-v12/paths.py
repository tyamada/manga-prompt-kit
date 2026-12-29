from depth import *
# Offset constraints in camera coordinates, sampled at 0.25 degrees.
control={
16:[(0,0,21),(77,0,0),(180,0,0),(540,0,0),(670,0,-2),(720,0,0),(1080,0,0),(1160,0,3),(1210,0,13),(1260,0,19),(1310,0,28),(1390,0,23)],
17:[(0,0,-21),(55,0,-6),(180,0,0),(300,0,0),(360,0,-5),(422,0,-14),(480,0,-6),(540,0,0),(650,0,0),(720,0,3),(810,0,16),(855,0,16),(900,0,3),(1080,0,0),(1166,-44,-4),(1200,-41,-18),(1217,-36,-26),(1260,0,-24),(1298,10,-30),(1367,0,-51),(1410,0,-37)],
19:[(0,0,0),(180,0,2),(260,0,8),(320,0,12),(360,0,10),(405,-17,4),(440,-15,-3),(482,0,0),(540,0,0),(720,0,0),(900,0,0),(984,0,0),(1030,0,-15),(1080,0,-30),(1130,0,-25),(1200,0,0)],
0:[(0,0,14),(65,0,0),(180,0,0),(360,0,0),(540,0,0),(720,0,0),(900,0,0),(1080,0,0),(1150,13,0),(1200,14,1),(1240,7,8),(1260,0,10),(1320,0,12),(1370,0,16),(1420,0,15)]}
def smooth_track(points):
    p=np.asarray(points,float)
    t=p[:,0];v=p[:,1:]
    dt=(np.roll(t,-1)-t)%N
    slope=(np.roll(v,-1,0)-v)/dt[:,None]
    before=np.roll(slope,1,0)
    slope=np.where(slope*before>0,2*before*slope/np.where(before*slope>0,before+slope,1),0)
    i=np.searchsorted(t,np.arange(N),side='right')-1;j=(i+1)%len(t)
    u=((np.arange(N)-t[i])/dt[i])[:,None]
    return v[i]+(v[j]-v[i])*u*u*(3-2*u)+dt[i,None]*u*(1-u)*((1-u)*slope[i]-u*slope[j])
def offsets():
    shifts=np.zeros((N,21,3))
    for a,keys in control.items():
        shifts[:,a]=np.einsum('ij,ijk->ik',smooth_track(keys),view[:,[0,2]])
    return shifts

def detailed(h):
    shift=offsets()
    localized=np.broadcast_to(shift[:,[0,19],None],(N,2,33,3)).copy()
    # Blend the front lock correction towards its tip near the neutral pose.
    x=np.clip((np.arange(33)-14)/6,0,1)
    feather=smooth_track([(0,1,0),(200,1,0),(1080,0,0),(1260,0,0),(1315,1,0)])[:,0]
    localized[:,0]*=(1-feather[:,None]*(1-x*x*(3-2*x)))[:,:,None]
    # For B7 solve only the necessary rows of the overlap with B6.
    bounds=np.zeros((N,33))
    for i in range(150,356):
        target=sheet(h[i,18]@view[i].T)
        for k,strip in enumerate(sheet(h[i,19]@view[i].T).reshape(32,4,3,3)):
            hi=span(strip,target)[1]
            if hi>-.5:bounds[i,k:k+2]=np.maximum(bounds[i,k:k+2],hi+.5)
    slim=spread(spread(bounds,.65,1,False),6)
    alpha=np.clip((np.arange(N)-310)/45,0,1)
    alpha=alpha*alpha*(3-2*alpha)
    localized[:,1]=localized[:,1]*alpha[:,None,None]+(1-alpha[:,None,None])*slim[:,:,None]*view[:,None,2]
    shift[:,[0,19]]=0
    return shift,localized
def apply(h,shift,localized):
    h+=shift[:,:,None,None]
    h[:,[0,19]]+=localized[:,:,:,None]
if __name__=='__main__':
    q,l,h=scene();b,patch,p,v,t=correct(q,h)
    apply(h,*detailed(h))
    for a,c in [(16,18),(17,18),(19,18),(19,4),(19,8),(0,9),(0,1)]:
        g=h[:,a]
        ix=[]
        for f in range(N):
            z=forbidden(sheet(g[f]),sheet(h[f,c]))
            if len(z) and ((z[:,0]<=0)&(z[:,1]>=0)).any():ix.append(f)
        u=g[::2];speed=norm(np.roll(u,-1,0)-u)
        print(names[a],names[c],len(ix),[(int(row[0]),int(row[-1])) for row in np.split(ix,np.where(np.diff(ix)>1)[0]+1) if len(row)],speed.max(),np.unravel_index(speed.argmax(),speed.shape)[0]*2)
