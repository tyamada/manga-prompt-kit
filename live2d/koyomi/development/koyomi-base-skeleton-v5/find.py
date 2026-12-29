from run import *
rng=np.random.default_rng(593)
for j in range(24):
 spec={}
 for k in ['Waist','Chest','Head','Shoulder.R','Elbow.R','Wrist.R','Hip.R','Knee.R','Shoulder.L','Elbow.L']:
    n=N[k]['axes']
    spec[k]=[rng.uniform(a['min'],a['max']) for a in n]
 t=np.arange(121)/120
 x=pack({k:np.sin(np.pi*t[:,None])**2*V(v)*(1-.35*np.sin(2*np.pi*t[:,None]+i)**2) for i,(k,v) in enumerate(spec.items())})
 b=solve(x)
 d=np.min(list(body(*fk(unpack(interpolate(b))))[1].values()),0)
 if d.min()<0:
    print(j,d.min(),repr(spec),flush=True)
    break
