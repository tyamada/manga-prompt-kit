from sweep import *
def run():
    q,l,h=scene()
    res=np.load('response.npz')
    h[:,18]+=res['back'][:,:,None]
    old=h.copy()
    apply(h,res['offsets'],res['local'])
    rows=[['id','before_step','after_step','before_second','after_second']]
    for n in range(21):
        row=[names[n]]
        for k in (1,2):
            for surface in (old,h):
                v=surface[::2,n]
                row.append(norm(np.diff(np.concatenate([v,v[:k]]),k,axis=0)).max())
        rows.append(row)
    write('bands.csv',rows)
    print('primary band maxima',np.array([r[1:] for r in rows[1:]]).max(0))
    ramps=list(csv.DictReader(open('ramp.csv')))
    log=[['path','frame','yaw','LR1_intersecting_hair']]
    for label in ['rise','fall','twice_up','twice_down']:
        g=np.array([float(r['lift_fraction']) for r in ramps if r['path']==label])
        wt=np.exp(-(np.minimum(np.arange(N),N-np.arange(N))/185)**4)
        amount=1-(1-g)**3*(1-wt)-wt*(1-g)**6.5
        _,w=swing(q[:,9],h[:,9],res['lift']*amount)
        for i in range(N):
            tri=sheet(w[i])
            other=set()
            for n,row in enumerate(h[i]):
                if n!=9 and overlaps(tri,sheet(row)):other.add(names[n])
            if i%180==0:
                for (k,j,_),p in zip(extras,res['patches']):
                    if k*180==i and overlaps(tri,sheet(p)):other.add(names[j])
            assert 'F1' not in other
            log.append([label,i,i/4,','.join(sorted(other))])
    write('ramp_hair.csv',log)
if __name__=='__main__':run()
