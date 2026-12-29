from run import *
def verify(f):
    a=np.load(f)
    x=a['v5']
    assert ((x>=lo)&(x<=hi)).all()
    stats,bad=audit_path(x,True,8)
    if bad:print(f.stem,{k:np.where(v)[0][:8] for k,v in bad.items()},flush=True)
    assert not bad
    row=[f.stem]
    for y,cloth_fn in [(a['v4'],garment),(x,dress)]:
        p,r=fk(unpack(y))
        assert max(abs(norm(p[k]-p[n['parent']])-norm(V(n['local']))).max() for k,n in N.items() if n['parent'])<.001
        mesh=np.concatenate(list(cloth_fn(p,r).values()),1)+a['translation'][:,None,None]
        row.extend([round(float(norm(np.diff(mesh,n=i,axis=0)).max()),4) for i in (1,2)])
    row.extend([round(float(stats[k].min()),6) for k in ['body','cloth','digits.R','digits.L']])
    return row
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:rows=list(pool.map(verify,sorted((base/'tracks').glob('*.npz'))))
    with open(base/'recheck.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['motion','mesh_step4','mesh_second4','mesh_step5','mesh_second5','body_min','cloth_min','right_min','left_min'])
        w.writerows(rows)
    print('verified',len(rows)*961)
