from guard import *
from concurrent.futures import ProcessPoolExecutor
def samples():
    rng=np.random.default_rng(44827)
    # 16 rows, distinct balanced columns sharing one high and one low.
    comb=list(itertools.combinations(range(1,15),7))
    bits=np.zeros((16,len(axes)),bool)
    bits[0]=True
    for j,i in enumerate(rng.choice(len(comb),len(axes),replace=False)):
        bits[list(comb[i]),j]=True
    for i,j in itertools.combinations(range(len(axes)),2):
        assert len(set((2*bits[:,i]+bits[:,j]).tolist()))==4
    eps=(hi-lo)*.01
    for t in [lo,lo+eps,hi-eps,hi]:yield 'axis',np.diag(t)
    for d in [0,eps]:yield 'pairs',np.where(bits,hi-d,lo+d)
    yield 'uniform',rng.uniform(lo,hi,(1024,len(axes)))
    u=rng.random((512,len(axes)))
    yield 'limits',lo+np.where(u<.5,.06*u,1-.06*(1-u))*(hi-lo)
    for side in sides:
        for parts in [['Clavicle','Shoulder','Elbow','Wrist'],['Hip','Knee','Ankle','Ball'],fingers]:
            yield 'chain',rng.uniform(lo,hi,(64,len(axes)))*columns(parts,side)
    for f in sorted((v3/'motions').glob('*.json')):
        yield f.stem,pack({k:V(a) for k,a in json.loads(f.read_text())['degrees'].items()})
    yield 'idle',np.concatenate([pack(trajectory(p or {'Pelvis':[0,0,0]},[1])) for p in D['poses'].values()])
def test(batch):
    name,x=batch
    before,issues=inspect(x,True)
    y=solve(x)
    after,bad=inspect(y)
    assert not bad
    rows=[]
    for i in range(len(x)):
        rows.append([name,' '.join(k for k,v in issues.items() if v[i]),int(np.sum(x[i]!=y[i])),*[round(min(float(a[i]),5),7) if k=='cloth' else round(float(a[i]),7) for stats in [before,after] for k,a in stats.items()]])
    return rows,x,y
if __name__=='__main__':
    batches=[(name,x[i:i+128]) for name,x in samples() for i in range(0,len(x),128)]
    with ProcessPoolExecutor(4) as pool:results=list(pool.map(test,batches))
    rows=sum([r[0] for r in results],[])
    X,Y=[np.concatenate(v) for v in list(zip(*results))[1:]]
    np.savez_compressed('poses.npz',requested=X,corrected=Y)
    with open('audit.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['id','set','detected','adjusted_axes']+[s+k for s in ['before_','after_'] for k in ['body','cloth','right','left','min','max','flip']])
        w.writerows([i]+r for i,r in enumerate(rows))
    for k in dict.fromkeys(r[0] for r in rows):
        subset=[i for i,r in enumerate(rows) if r[0]==k]
        print(k,len(subset),sum(bool(rows[i][1]) for i in subset),sum(rows[i][2]>0 for i in subset))
    print('total',len(rows),'unchanged',np.all(X==Y,1).sum())
