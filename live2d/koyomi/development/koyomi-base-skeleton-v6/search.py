from base6 import *
rng=np.random.default_rng(651)
def generate(n):
    return pack({'Clavicle.R':rng.uniform([8,-4],[28,15],(n,2)),
    'Shoulder.R':rng.uniform([-25,22,31],[4,69,70],(n,3)),
    'Elbow.R':rng.uniform([66,18],[130,62],(n,2)),
    'Wrist.R':rng.uniform([-35,-3],[-9,18],(n,2))})
def sample():
    a=[]
    for i in range(55):
        x=generate(1000)
        p,r=fk(unpack(x))
        w=p['Wrist.R']
        good=(w[:,0]>6)&(w[:,1]>930)&(w[:,1]<1220)
        if good.any():
            x=x[good]
            p,r=fk(unpack(x))
            ok=np.min(list(body(p,r)[1].values()),0)>2
            if ok.any():a.append(x[ok])
    x=np.concatenate(a)
    print('single',len(x),flush=True)
    valid=[]
    for i in range(0,len(x),128):
        q=x[i:i+128]
        _,bad=scan(q,True)
        valid.extend(q[~np.logical_or.reduce(list(bad.values()),axis=0)] if bad else q)
    x=np.stack(valid)
    print('valid',len(x),flush=True)
    w=fk(unpack(x))[0]['Wrist.R']
    print(w.min(0),w.max(0))
    for i in np.argsort(-w[:,0])[:5]:print(x[i,24:33].round(1),w[i].round())
    np.save('single.npy',x)
if __name__=='__main__':sample()
