from dress import *
def main():
    q,l,h,_,theta=load_scene()
    _,_,orig,_,_=foundation()
    out=[['id','rest_v12_step','rest_v13_step','rest_v12_second','rest_v13_second','lift_step','lift_second','max_lift_surface_offset']]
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
        for n in [7,8,12,20]:
            delta=(h[f,n]-orig[f,n])@view[f].T
            checks.append([f/4,names[n],norm(delta[...,:2]).max(),abs(delta[...,2]).max()])
    write('projection.csv',[['angle','id','max_xy_change','max_depth_change'],*checks])
    assert max(r[2] for r in checks)<1e-6
    with open('sweep.csv') as f: cases=list(csv.DictReader(f))
    assert len(cases)==25 and sum(int(row['samples']) for row in cases)==36000
    assert all(sum(map(int,list(c.values())[2:22]))==0 for c in cases)
    with (home.parent/'koyomi-base-hair-skeleton-v12/results.csv').open() as f:
        before=list(csv.DictReader(f))
    summary=[['metric','v12','v13']]
    for k in ('length_error','LR1_step','LR1_second','band_step','band_second'):
        summary.append([k,*[max(float(c[k]) for c in rows) for rows in (before,cases)]])
    write('smoothness.csv',summary)
    print(summary)
if __name__=='__main__':main()
