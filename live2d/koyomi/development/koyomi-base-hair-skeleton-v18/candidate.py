from finish import *
from route import newpairs,pairs
tests=newpairs+pairs+[(13,19),(19,21),(0,21),(1,4),(2,3),(2,8),(4,15),(4,18),(4,10),(4,21),(3,21)]
layers18={0:132,1:149,2:130,3:139,4:169,7:196,8:205,11:178,12:185,19:155,13:0,20:0,6:154}
def interpolate(ii,s,blend=.11):
    times=np.array(ii)*180
    f=np.arange(N)
    i=np.searchsorted(times,f,'right')-1
    j=(i+1)%len(times)
    dt=(times[j]-times[i])%N
    x=((f-times[i])%N)/dt
    t=np.minimum(x,1-x)
    y=np.where(t<blend,t*t/(2*blend),t-blend/2)/(1-blend)
    u=np.where(x<.5,y,1-y)
    return s[i]+(s[j]-s[i])*u[:,None,None,None]
def rings(w,h,a,r,ii):
    v=np.einsum('fij,fklj->fkli',R[ii],h[ii*180,a])
    x,y=v[...,0],v[...,1]
    f=np.arange(N)
    radius=np.full(N,r,dtype=float)
    if a in (11,12,7,8):
        radius+=74*np.exp(-((f-538)/157)**2)
    if a in (11,12):
        radius+=54*np.exp(-((f-900)/104)**2)
    rad=y*0+radius[ii*180,None,None]
    if a==2:rad=np.maximum(111,abs(x).max((0,2))[None,:,None]+2)+y*0
    if a==0:
        assert list(ii)==[0,1,5,6,7]
        rad[2]=126+.25*np.arange(33)[:,None]
        rad[3]=127+.25*np.arange(33)[:,None]
    az=ii[:,None,None]*np.pi/4+np.arcsin(np.clip(x/rad,-1,1))
    if a==0:az[2]=ii[2]*np.pi/2+np.pi-az[2]
    delta=(np.roll(az,-1,0)-az+np.pi)%(2*np.pi)-np.pi
    if a in (11,12):
        delta[4]=az[5]-az[4]-2*np.pi
    s=np.stack((az,y,rad),-1)
    t=s.copy()
    t[...,0]=0
    u=interpolate(ii,t,.044)
    f=np.arange(N)
    i=np.searchsorted(ii*180,f,'right')-1
    ramp=interpolate(ii,np.arange(len(ii))[:,None,None,None],.044)[:,0,0,0]
    j=(i+1)%len(ii);i=i%len(ii)
    angle=az[i]+delta[i]*((ramp-i)/(j-i))[:,None,None]
    if a in (11,12,7,8):u[...,2]=radius[:,None,None]
    w[:,a]=np.stack([u[...,2]*np.sin(angle),u[...,1],u[...,2]*np.cos(angle)],-1)
def model(h):
    w=h.copy()
    for a,r in layers18.items():
        ii=np.where(visible[:,a])[0]
        if a in (20,13):continue
        if a!=19:
            rings(w,h,a,r,ii)
        else:
            v=np.einsum('fij,fklj->fkli',R,h[::180,a])
            v[...,2]=-np.array([218,209,211,178,189,249,250,245])[:,None,None]+.0014*v[...,0]**2+.0007*v[...,1]**2
            w[:,a]=interpolate(ii,np.einsum('fji,fklj->fkli',R,v),.045)
    f=np.arange(N)
    w[:,13]+=np.exp(-((f-415)/75)**4)[:,None,None,None]*np.clip(np.arange(33)/9,0,1)[None,:,None,None]*view[360,2]*24
    w[540,13]=h[540,13]
    w[:,13]+=np.exp(-((f-332)/33)**4)[:,None,None,None]*np.clip(np.arange(33)/9,0,1)[None,:,None,None]*view[360,2]*4
    w=speedfit(w)
    w[:,13]+=3.1*np.maximum(0,1-abs(f-329)/30)[:,None,None,None]**2*np.clip(np.arange(33)/9,0,1)[None,:,None,None]*view[329,2]
    w[:,13,0]=h[:,13,0]
    w[:,0]+=4.85*np.exp(-((f-1357)/44)**4)[:,None,None,None]*view[1357,2]
    # Separate folded rows near the frontal view by depth, including the loop seam.
    near=np.minimum(f,N-f)
    for j,slope,center in [(1,.18,20),(11,.15,20),(12,.48,16)]:
        fall=np.cos(np.minimum(near,180)*np.pi/360)**2
        rows=np.arange(33)-center
        w[:,j,...,2]+=slope*rows[None,:,None]*fall[:,None,None]
    return w
def filter_path(v,a):
    # Smooth the motion on both sides of a locked camera, restoring the exact two screen coordinates.
    z=v.copy()
    for _ in range(5):
        z=.5*z+.25*(np.roll(z,1,0)+np.roll(z,-1,0))
    for k in np.where(visible[:,a])[0]:
        f=k*180
        e=(v[f]-z[f])@R[k,:2].T@R[k,:2]
        ix=np.arange(-22,23)
        z[(f+ix)%N]+=e[None]*np.cos(ix*np.pi/44)[:,None,None,None]**2
    return z
def speedfit(w):
    path=tmp.name+'/cap.so'
    subprocess.run(['c++','-std=c++17','-shared','-O3','-fPIC','cap.cpp','-o',path],check=True)
    cap=ct.CDLL(path).cap
    cap.restype=None
    z=np.ascontiguousarray(view[:,2])
    for a,target in [(13,1.93),(7,2.575),(8,2.34),(11,2.398),(12,2.635),(19,2.511),(20,1.861)]:
        v=np.ascontiguousarray(w[:,a])
        pins=np.zeros(N,np.int32);pins[::180]=visible[:,a]
        cap(ptr(v),ptr(z),ptr(pins),N,99,ct.c_double(target/2),1400,1)
        v=filter_path(v,a)
        cap(ptr(v),ptr(z),ptr(pins),N,99,ct.c_double(target/2),2000,0)
        w[:,a]=v
    return w
if __name__=='__main__':
    q,l,h,p,t=load_scene()
    w=model(h)
    error=norm(np.einsum('fij,faklj->fakli',R[:,:2],w[::180]-h[::180]))
    assert error[visible].max()<1e-6
    np.savez_compressed('curves.npz',rows=w[:,list(layers18)],ids=list(layers18))
