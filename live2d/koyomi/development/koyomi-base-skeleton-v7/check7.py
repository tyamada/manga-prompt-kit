import sys,numpy as np
sys.path.insert(0,'../koyomi-base-skeleton-v5')
from fit5 import *
a=np.fromfile('samples.bin',dtype=np.float64).reshape(-1,104+6480)
def inspect(row):
    p,r=fk(unpack(row[:,:104]))
    b,g=body(p,r)
    arr=np.split(row[:,104:].reshape(len(row),108,20,3),[20,26,34,67,75],axis=1)
    m=dict(zip(panels,arr))
    np.testing.assert_allclose(m['belt'][:,0],m['shirt'][:,-1])
    z=np.stack([audit(v,ref[k]) for k,v in m.items()])
    return np.column_stack([np.min(list(g.values()),0),np.minimum(5,np.min(list(contacts(m,b).values()),0)),np.minimum(*[finger_gap(p,s) for s in sides]),z[:,:,0].min(0),z[:,:,1].max(0),z[:,:,2].sum(0),crossings(m).sum((1,2))])
def report(x):
    z=np.vstack([inspect(x[i:i+100]) for i in range(0,len(x),100)])
    print(len(x),z.min(0),z.max(0),flush=True)
    assert np.isfinite(z).all() and z[:,:3].min()>=0 and z[:,3].min()>=.5 and z[:,4].max()<=1.65 and not z[:,5:].any()
    return z
if __name__=='__main__':
    z=np.empty((len(a)*2-1,7))
    z[::2]=report(a)
    z[1::2]=report((a[1:]+a[:-1])*.5)
    assert np.all((lo<=a[:,:104]) & (a[:,:104]<=hi))
    np.savetxt('audit.csv',np.column_stack([np.arange(len(z))*.5,z]),delimiter=',',fmt='%.6f',header='tick,body,cloth_cap5,fingers,min_ratio,max_ratio,reverse,cross',comments='')
