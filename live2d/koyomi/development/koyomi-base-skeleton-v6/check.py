from build import *
from concurrent.futures import ProcessPoolExecutor
def check(name):
    records=[]
    for t in np.array_split(np.arange(961),8):
        y,p,r,mesh,d=sample(name,t/8)
        assert np.isfinite(y).all() and ((y>=lo)&(y<=hi)).all()
        assert max(abs(norm(p[k]-p[n['parent']])-norm(V(n['local']))).max() for k,n in N.items() if n['parent'])<.001
        b,g=body(p,r)
        z=np.stack([audit(m,ref[k]) for k,m in mesh.items()])
        np.testing.assert_allclose(mesh['shirt'][:,-1],mesh['belt'][:,0],atol=1e-8)
        metrics=np.stack([np.min(list(g.values()),0),np.minimum(5,np.min(list(contacts(mesh,b).values()),0)),
                          np.minimum(*[finger_gap(p,s) for s in sides]),z[:,:,0].min(0),z[:,:,1].max(0),z[:,:,2].sum(0),crossings(mesh).sum((1,2))],1)
        if not (np.isfinite(metrics).all() and (metrics[:,:3]>=0).all() and metrics[:,3].min()>=.5 and metrics[:,4].max()<=1.65 and not metrics[:,5:].any()):
            raise ValueError((name,t[0],metrics.min(0),metrics.max(0)))
        records.extend([[name,int(i),*data.round(6)] for i,data in zip(t,metrics)])
    return records

def compare(k):
    v=read(k)
    before=v['v5']
    y,p,r,m,d=sample(k,np.arange(121))
    if k!='crossArms':np.testing.assert_array_equal(y,before)
    np.testing.assert_array_equal(d,v['translation'])
    a,b=fk(unpack(before))
    orig=dress(a,b)
    def stats(x,p,mesh):
        h=mesh['shirt'][:,-1]+d[:,None]
        return [norm(x.flatten())/norm(v['input'].flatten()),abs(np.diff(x,axis=0)).max(),abs(np.diff(x,2,axis=0)).max(),
                (p['Wrist.R'][:,0]-p['Wrist.L'][:,0]).max(),
                *[norm(p['Wrist'+s]-p['Wrist'+s][0]).max() for s in sides],
                norm(np.diff(h,axis=0)).max(),norm(np.diff(h,2,axis=0)).max(),norm(np.diff(mesh['shirt'][:,-1],2,axis=0)).max()]
    for key in orig:
        np.testing.assert_allclose(orig[key][[0,-1]],m[key][[0,-1]],atol=1e-6)
    return [[k,ver,*np.round(stats(*args),6)] for ver,args in [(5,(before,a,orig)),(6,(y,p,m))]]
def projected():
    y,p,r,m,d=sample('crossArms',np.arange(121))
    A,B,C,D=[p[k] for k in ('Elbow.R','Wrist.R','Elbow.L','Wrist.L')]
    hits=[]
    for i,(a,b,c,d) in enumerate(zip(A,B,C,D)):
        mat=np.stack([b-a,c-d],1)[:2]
        if abs(np.linalg.det(mat))<1e-8:continue
        u,v=np.linalg.solve(mat,(c-a)[:2])
        if 0<u<1 and 0<v<1:
            z=(a+u*(b-a)-c-v*(d-c))[2]
            hits.append([i,z])
    assert hits and min(z for i,z in hits)>0
    assert len(hits)==hits[-1][0]-hits[0][0]+1
    print('forearms',hits[0],hits[-1],min(z for i,z in hits))
if __name__=='__main__':
    keys=list(json.loads((root6/'skeleton.json').read_text())['motions'])
    projected()
    rows=sum([compare(k) for k in keys],[])
    with ProcessPoolExecutor(4) as pool:records=sum(pool.map(check,keys),[])
    for name,header,data in [('audit','motion tick body cloth_cap5 digits min_ratio max_ratio reversed crossed',records),
                             ('comparison','motion version angle_ratio max_step max_second wrist_overlap travel_R travel_L hem_step hem_second local_hem_second',rows)]:
        with open(root6/(name+'.csv'),'w') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(header.split());w.writerows(data)
    print(len(records))
