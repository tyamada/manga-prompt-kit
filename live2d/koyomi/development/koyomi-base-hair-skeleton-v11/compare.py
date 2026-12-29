from dress import *
def main():
    q,l,h,_,theta=load_scene()
    _,_,orig,_,_=initial()
    out=[['id','rest_v10_step','rest_v11_step','rest_v10_second','rest_v11_second','lift_step','lift_second','max_lift_surface_offset']]
    raised_rows=np.array([bend(row,1,m) for row,m in zip(h,raised)])
    _,raised_rows[:,9]=motion(q,h,theta,np.ones(N))
    raised_rows[:,13,0]=h[:,13,0]
    def delta(x,k):
        a=x[::2]
        return norm(np.diff(np.concatenate([a,a[:k]]),k,axis=0)).max()
    for n,key in enumerate(names):
        out.append([key,*[delta(row[:,n],k) for k in (1,2) for row in (orig,h)],*[delta(raised_rows[:,n],k) for k in (1,2)],norm(raised_rows[:,n]-h[:,n]).max()])
    write('bands.csv',out)
    old=home.parent/'koyomi-base-hair-skeleton-v10'
    with (old/'ramp.csv').open() as f: reference=list(csv.DictReader(f))
    with open('sweep.csv') as f: cases=list(csv.DictReader(f))
    assert len(cases)==25 and sum(int(row['samples']) for row in cases)==36000
    assert all(sum(map(int,list(c.values())[2:12]))==0 for c in cases)
    out=[['case','samples','LR1_head_before','LR1_head_after','clothing_before','clothing_after']]
    for c in cases[-4:]:
        rows=[r for r in reference if r['path']==c['case']]
        assert len(rows)==int(c['samples'])
        out.append([c['case'],len(rows),sum(int(r['LR1_head']) for r in rows),c['LR1_head'],sum(bool(r['clothing_locks']) for r in rows),c['any_coat']])
    write('ramp_comparison.csv',out)
    for k in ('length_error','LR1_step','LR1_second','band_step','band_second'):
        print(k,max(float(c[k]) for c in cases))
if __name__=='__main__':main()
