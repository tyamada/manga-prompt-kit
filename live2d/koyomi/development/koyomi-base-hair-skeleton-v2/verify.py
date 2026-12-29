from rig import *
from itertools import product
def verify():
    m=load(home/'hair.json');g=load(home/'hair.gltf')
    for path,sha in obs['sources'].items():assert hashlib.sha256((art/path).read_bytes()).hexdigest()==sha
    blob=base64.b64decode(g['buffers'][0]['uri'].split(',')[1])
    lines=np.frombuffer(blob,dtype='<f4').reshape(-1,3)[:336]
    assert len(g['nodes'])==191
    rng=np.random.default_rng(2207)
    worst=0;min_gap=2;singles=total=limited=0;maxlen=0
    tests=[['strand','shape','single_count','combined_count','guarded','min_radius','max_length_error']]
    for h,(k,v) in enumerate(m['locks'].items()):
        lim=A(v['limits'])
        assert lim.shape==(8,3,2) and (lim[:,:,0]<0).all() and (lim[:,:,1]>0).all()
        p=A(v['rests']['base']['xyz'])
        np.testing.assert_allclose(lines[h*16:h*16+16],np.stack([p[:-1],p[1:]],1).reshape(-1,3),atol=.0001)
        point=np.zeros(3)
        for j in range(9):
            idx=1+h*9+j;n=g['nodes'][idx]
            assert idx in g['nodes'][idx-1 if j else 0]['children']
            point+=n['translation'];np.testing.assert_allclose(point,p[j],atol=1e-6)
        for a,s in v['rests'].items():
            p=A(s['xyz']);f=A(s['axes'])
            np.testing.assert_allclose(f@f.transpose(0,2,1),np.broadcast_to(np.eye(3),f.shape),atol=1e-8)
            assert np.min(np.linalg.det(f))>.99999 and gap(p)>1.039
            if a!='base':worst=max(worst,norm(proj(p,a)-curves[k][a]['line']).max())
            t=np.zeros((48,8,3))
            for i,j,b in product(range(8),range(3),range(2)):t[6*i+2*j+b,i,j]=lim[i,j,b]
            y=pose(p,f,t);assert gap(y).min()>1.0159
            singles+=len(t)
            raw=np.concatenate([np.broadcast_to(A(list(product([-1,1],repeat=3)))[:,None],(8,8,3)),rng.uniform(-1,1,(100,8,3))])
            q=raw*np.where(raw<0,-lim[:,:,0],lim[:,:,1])
            trial,q,count=guard(s,lim,q)
            limited+=count;total+=len(q)
            assert gap(trial).min()>=1.01
            zz=np.concatenate([y,trial]);lo=gap(zz).min()
            e=abs(norm(np.diff(zz,axis=1))-s['lengths']).max()
            assert e<.00001
            min_gap=min(min_gap,lo);maxlen=max(e,maxlen)
            tests.append([k,a,len(t),len(q),count,round(lo,6),float(e)])
    table('range-check.csv',tests)
    rec=list(csv.DictReader((home/'projection.csv').open(encoding='utf-8-sig')))
    assert len(rec)==1179 and abs(max(float(r['view_px']) for r in rec)-worst)<.001
    stats={}
    def summarize(label,rows):
        x=A([[float(r[n]) for n in ['v1_px','base_px','view_px']] for r in rows])
        stats[label]=dict(count=len(rows),mean=x.mean(0).round(3).tolist(),median=np.median(x,0).round(3).tolist(),maximum=x.max(0).round(3).tolist())
    summarize('all',rec)
    b=[r for r in rec if r['strand'].startswith('B')]
    summarize('rear_diagonals',[r for r in b if int(r['angle'])%90])
    for a in angles:summarize('rear_'+a,[r for r in b if r['angle']==a])
    summary=dict(projection=stats,axis_limits=singles,combined=total,reduced=limited,minimum_normalized_radius=min_gap,max_length_error=maxlen)
    dump('verification.json',summary)
    print(stats['all'],stats['rear_diagonals'],singles,total,limited,min_gap,maxlen)
if __name__=='__main__':verify()
