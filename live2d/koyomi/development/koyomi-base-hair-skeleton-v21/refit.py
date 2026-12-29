from surface import *
data=np.load('rotation.npz')
q=data['q'];L=data['L']
for j in range(9):
    ref=q[0,j].copy()
    side=-1 if j in [0,1,5,6] else 1
    if j>=5:
        ref[:,0]=side*np.linspace(86,94,9)
        ref[:,2]=np.linspace(64,56,9)
    poses=[]
    for k,M in enumerate(R):
        if not visible[k,j]:
            poses.append(ref)
            continue
        xy=uv[k,j]
        dz=np.sqrt(L[j]**2-norm(np.diff(xy,axis=0))**2)
        signs=((np.arange(256)[:,None]>>np.arange(8))%2)*2-1
        z=np.pad(np.cumsum(signs*dz,1),((0,0),(1,0)))
        # Conservative depth envelope from the head hull in this camera.
        foot=xy@M[:2]
        slope=A@M[2]
        plane=limit+2-foot@A.T
        options=[]
        for sign in [-1,1]:
            valid=slope*sign>1e-5
            depth=(plane[:,valid]/(slope[valid]*sign)).min(1)
            depth[(plane[:,abs(slope)<1e-5]<0).any(1)]=-999
            start=np.maximum((depth-z*sign).max(1),((ref@M[2]-z)*sign).mean(1))
            options.append(foot+(z+start[:,None]*sign)[:,:,None]*M[2])
        x=np.concatenate(options)
        cost=(norm(x-ref)**2).mean(1)+norm(x[:,0]-ref[0])**2*.6+300*norm(np.diff(normalized(np.diff(x,axis=1)),axis=1)).sum(1)
        poses.append(x[cost.argmin()])
    poses=np.array(poses)
    f=np.arange(8)*90
    r=enforce(periodic(f,poses),L[j])
    for radius in [22,14,9]:
        gain=np.exp(-.5*(np.fft.rfftfreq(720)*2*np.pi*radius)**2)
        avg=np.fft.irfft(np.fft.rfft(r,axis=0)*gain[:,None,None],axis=0)
        r=enforce(avg+periodic(f,poses-avg[f]),L[j])
    q[:,j]=r
for j in [12]:
    f=np.arange(8)*90
    poses=q[f,j].copy()
    poses[5:7]=q[[450,540],11]+[10,0,-22]
    q[:,j]=enforce(periodic(f,poses),L[j])
for j in [5,6,7,8,12]:
    f=np.arange(8)*90 if j==12 else np.where(visible[:,j])[0]*90
    r=q[:,j]
    poses=r[f].copy()
    for radius in [25]*6+[16]*4+[9]*3:
        gain=np.exp(-.5*(np.fft.rfftfreq(720)*2*np.pi*radius)**2)
        avg=np.fft.irfft(np.fft.rfft(r,axis=0)*gain[:,None,None],axis=0)
        r=enforce(avg+periodic(f,poses-avg[f]),L[j])
    q[:,j]=r
for j,k,dx,dz in [(5,3,-90,-90),(6,3,-80,-90),(7,5,65,-80),(8,5,72,-90),(1,5,-59,-62),(3,3,52,-62)]:
    t=np.arange(720)
    w=np.maximum(0,1-((t-90*k)/(123 if j>=5 else 89))**2)**3
    q[:,j]+=w[:,None,None]*((dx*rot(t/2)[:,0]+dz*rot(t/2)[:,2])[:,None] if j>=5 else dx*R[k,0]+dz*R[k,2])
for j in [5,6,7,8]:
    w=np.maximum(0,1-((np.arange(720)-360)/111)**2)**3
    f=np.where(visible[:,j])[0]*90
    w-=periodic(f,w[f])
    q[:,j]+=w[:,None,None]*np.array([70 if j<7 else -70,0,115])
clear(q);stats(q)
for j,k in [(5,3),(6,3),(7,5),(8,5),(1,5),(3,3)]:print(j,(q[k*90,j]@R[k].T)[:,0].round())
np.savez_compressed('clear.npz',q=q,L=L)
