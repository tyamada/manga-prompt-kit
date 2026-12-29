from art import *
from itertools import product
# Camera rays through the authored landmarks. No model files are inputs.
signs=np.array(list(product([-1.,1.],repeat=8)))
def unit(v):return v/np.maximum(norm(v)[...,None],1e-9)
def local_fit(j):
    ids=np.flatnonzero(visible[:,j])
    P=uv[ids,j]
    bones=np.diff(P,axis=1)
    ll=norm(bones)
    length=ll.max(0)*1.025
    depths=np.sqrt(np.maximum(0,length**2-ll**2))
    M=R[ids];prior=np.linalg.lstsq(M[:,:2].reshape(-1,3),P.transpose(0,2,1).reshape(-1,9),rcond=None)[0].T
    # Evaluate complete depth paths, penalizing sharp bends and excessive distance from the head.
    delta=depths[:,None,:]*signs
    z=np.concatenate([np.zeros((*delta.shape[:2],1)),np.cumsum(delta,axis=-1)],axis=-1)
    expected=(M[:,2]@prior.T)[:,None,:]
    off=(expected-z).mean(2)*.37+expected[:,:,0]*.63
    paths=[]
    for side in [-1,1]:
        rr=np.array([98,122,107]) if j<13 else np.array([101,122,110])
        # conservative radius on the nearer side
        limit=np.sqrt(np.maximum(0,1-(P[:,:,0]/rr[0])**2-(P[:,:,1]/rr[1])**2))*rr[2]
        zz=z+side*np.maximum(off*side,np.where(limit[:,None]>0,limit[:,None]-side*z,-500).max(2))[...,None]
        paths.append(zz)
    z=np.concatenate(paths,axis=1)
    xyz=np.einsum('akd,adi->aki',P,M[:,:2])[:,None]+z[...,None]*M[:,None,None,2]
    root=xyz[:,:,0]
    d=unit(np.diff(xyz,axis=2))
    nearest=norm((xyz[:,:,:-1]+xyz[:,:,1:])*.5/[92,114,101]).min(2)
    shape=np.sum(norm(np.diff(d,axis=2))**2,2)
    score=shape*1.5+((z-expected)**2).mean(2)*.0004+((z[:,:,0]-expected[:,:,0])/34)**2+np.maximum(0,1-nearest)**2*200
    if j==13:
        score+=np.maximum(0,norm(root-[0,115,0])-69)**2*100
        score+=np.maximum(0,np.abs(root[:,:,2])-55)**2*.05
    # Keep diverse candidates for the cyclic shortest path.
    pick=np.argsort(score,axis=1)[:,:52]
    def subset(x):return x[np.arange(len(ids))[:,None],pick]
    score=subset(score);xyz=subset(xyz);d=subset(d)
    trans=[]
    for k in range(len(ids)):
        dist=(ids[k]-ids[k-1])%8
        diff=d[k-1,:,None]-d[k,None,:]
        trans.append(((diff**2).sum((2,3))*.32+((xyz[k-1,:,None]-xyz[k,None,:])**2).mean((2,3))*.00045)/dist)
    costs=np.where(np.eye(52),score[0],np.inf);trace=[]
    for k in range(1,len(ids)):
        v=costs[:,:,None]+trans[k][None]
        trace.append(v.argmin(1))
        costs=v.min(1)+score[k]
    pair=np.unravel_index((costs+trans[0].T).argmin(),costs.shape)
    path=[pair[1]]
    for back in trace[::-1]:path.insert(0,back[pair[0],path[0]])
    return xyz[np.arange(len(ids)),path],length
def rig():
    keys=np.empty((8,21,9,3));lengths=[]
    for j in range(21):
        idx=np.flatnonzero(visible[:,j])
        x,L=local_fit(j)
        lengths.append(L)
        for i in range(8):
            k=np.searchsorted(idx,i)%len(idx)
            t=((i-idx[k-1])%8)/((idx[k]-idx[k-1])%8)
            keys[i,j]=x[k-1]*(1-t)+x[k]*t
    return keys,np.array(lengths)
def pose(raw,L):
    return raw[:,:,:1]+np.cumsum(np.concatenate([np.zeros_like(raw[:,:,:1]),unit(np.diff(raw,axis=2))*L[...,None]],2),2)
if __name__=='__main__':
    k,L=rig();y=np.arange(721)*.5
    x=pose(sample(k,y),L)
    e=norm(transform(R[:,:2],x[::90][:-1])-uv)
    print(np.nanmax(e),np.nanmean(e),norm(np.diff(x,axis=0)).max(),norm(np.diff(x,2,axis=0)).max())
    print(np.round(k[:,13,0],1),norm(x[:,13,0]-[0,115,0]).min(),norm(x[:,13,0]-[0,115,0]).max())
    print('head gap',norm(x/[90,113,100]).min(),'bounds',abs(x).max((0,1,2)))
    np.savez_compressed('design.npz',xyz=k,lengths=L,ids=names)
