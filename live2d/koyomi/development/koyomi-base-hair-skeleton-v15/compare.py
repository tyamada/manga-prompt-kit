from dress import *
def main():
    q,l,h,_,theta=load_scene()
    _,_,orig,_,_=base_flow()
    out=[['id','rest_v14_step','rest_v15_step','rest_v14_second','rest_v15_second','lift_step','lift_second','max_lift_surface_offset']]
    raised_rows=np.array([bend(row,1,m) for row,m in zip(h,raised)])
    _,raised_rows[:,9]=motion(q,h,theta,np.ones(N))
    raised_rows[:,13,0]=h[:,13,0]
    def delta(x,k):
        a=x[::2]
        return norm(np.diff(np.concatenate([a,a[:k]]),k,axis=0)).max()
    for n,key in enumerate(names):
        out.append([key,*[delta(row[:,n],k) for k in (1,2) for row in (orig,h)],*[delta(raised_rows[:,n],k) for k in (1,2)],norm(raised_rows[:,n]-h[:,n]).max()])
    write('bands.csv',out)
    checks=[]
    for f in range(0,N,180):
        for n in [3,8,11,12,19,20]:
            delta=(h[f,n]-orig[f,n])@view[f].T
            checks.append([f/4,names[n],norm(delta[...,:2]).max(),abs(delta[...,2]).max()])
    write('projection.csv',[['angle','id','max_xy_change','max_depth_change'],*checks])
    assert max(r[2] for r in checks)<1e-6
    with open('sweep.csv') as f: cases=list(csv.DictReader(f))
    assert len(cases)==25 and sum(int(row['samples']) for row in cases)==36000
    assert all(sum(map(int,list(c.values())[2:30]))==0 for c in cases)
    with (home.parent/'koyomi-base-hair-skeleton-v14/sweep.csv').open() as f:
        before=list(csv.DictReader(f))
    summary=[['metric','v14','v15']]
    for k in ('length_error','LR1_step','LR1_second','band_step','band_second'):
        summary.append([k,*[max(float(c[k]) for c in rows) for rows in (before,cases)]])
    assert all(r[2]<=r[1]+1e-8 for r in summary[1:])
    write('smoothness.csv',summary)
    with (home.parent/'koyomi-base-hair-skeleton-v12/bands.csv').open() as f:
        limits={r['id']:float(r['rest_v12_step']) for r in csv.DictReader(f)}
    table=[['strand','v12_turn','v14_turn','v15_turn','v15_max_25_conditions']]
    for a in [8,20]:
        n=names[a]
        peak=max(float(c[n+'_step']) for c in cases)
        table.append([n,limits[n],*out[a+1][1:3],peak])
        assert peak<=max(float(c[n+'_step']) for c in before)+1e-8
    write('movement.csv',table)
    print(table,summary)
if __name__=='__main__':main()
