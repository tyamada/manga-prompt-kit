from render import *
def sweep(group):
    q,l,h,patch,t=load_scene()
    cols=['F1_F2','SL1_B7','B4_head','LR1_head','any_coat','B4_B6','B5_B6','B6_B7','F1_LR1','B6_head','F2_SR2','SL1_SL2','LL1_head','LL2_head','SL2_head','SL1_LL2','LL1_B8','SL2_B7','SR2_head','SL1_head','B6_B8','F1_SL1','B7_B8','F4_LL1','F4_SL2','LL1_LL2','SL2_LL1','SL2_LL2','SL1_LL1','SL2_B8','B4_B7','F1_B7','F2_B7','F3_B7','F2_F4','F5_B7','LL2_B7','LL1_B7','F4_B7','F4_B8','F1_B8','F1_F4','F1_LL1','F2_B8','F2_F3','F3_SL1','F4_LL2','F4_SL1','F5_LL2','F5_scalp','F1_scalp','B7_scalp','F4_scalp','B1_B7','F2_F5','F3_F4','F3_SL2','F5_B3','F5_B6','F5_LR2']
    stats=[['case','samples',*cols,'length_error','LR1_step','LR1_second','band_step','band_second','peak_bend','SL2_step','B8_step','F4_step','LL1_step','B7_step','F2_step','F3_step','F5_step','SL1_step']]
    failed=[['case','frame','angle','lift','pair']]
    skin=np.ascontiguousarray(V[F]);base=body(0);diff=body(48)-base
    for case in range(group,25,4):
        u=np.arange(N)/N
        g=np.full(N,case/20)
        if case>20:
            g=(1-np.cos((2 if case<23 else 4)*np.pi*u+((case-21)%2)*np.pi))/2
            if case>=23:g=g**1.4
        name=['rise','fall','twice_up','twice_down'][case-21] if case>20 else '%03d'%(case*5)
        m=rot(yaw,g*pitch)
        p,w=motion(q,h,t,g)
        assert np.isfinite(w).all()
        count=np.zeros(len(cols),int)
        visible_rows=np.empty_like(h[::2])
        peak=0.
        for i in range(N):
            tri=pose_at(h,patch,w[i],i,g[i],m[i])
            if i%2==0:
                v=bend(h[i],g[i],m[i]);v[9]=w[i];v[13,0]=h[i,13,0]
                visible_rows[i//2]=v
                peak=max(peak,norm(v-h[i]).max())
            coat=base+g[i]*diff
            top=coat[...,1].max()
            bad=[]
            for n,r in enumerate(tri):
                if (r@m[i,1]).min()<=top and contact(r@m[i].T,coat):bad.append(names[n])
            events=[contact(tri[a],tri[b] if b<21 else skin) for a,b in [(0,1),(7,19),(16,21),(9,21),(16,18),(17,18),(18,19),(0,9),(18,21),(1,6),(7,8),(11,21),(12,21),(8,21),(7,12),(11,20),(8,19),(6,21),(7,21),(18,20),(0,7),(19,20),(3,11),(3,8),(11,12),(8,11),(8,12),(7,11),(8,20),(16,19),(0,19),(1,19),(2,19),(1,3),(4,19),(12,19),(11,19),(3,19),(3,20),(0,20),(0,3),(0,11),(1,20),(1,2),(2,7),(3,12),(3,7),(4,12),(4,21),(0,21),(19,21),(3,21),(13,19),(1,4),(2,3),(2,8),(4,15),(4,18),(4,10)]]
            events.insert(4,bool(bad))
            count+=np.array(events)
            if any(events):
                failed.append([name,i,i/4,g[i],' '.join(c for c,b in zip(cols,events) if b)+' '+','.join(bad)])
        def peak_values(v):
            return [norm(np.diff(np.concatenate([v,v[:k]]),k,axis=0)).max() for k in [1,2]]
        err=np.abs(norm(np.diff(p,axis=1))-l[9]).max()
        stats.append([name,N,*count,err,*peak_values(p[::2]),*peak_values(visible_rows),peak,peak_values(visible_rows[:,8])[0],peak_values(visible_rows[:,20])[0],*[peak_values(visible_rows[:,a])[0] for a in (3,11,19,1,2,4,7)]])
        print(name,count.sum(),*stats[-1][-2:],flush=True)
    return stats,failed
if __name__=='__main__':
    import multiprocessing as mp
    with mp.get_context('spawn').Pool(4) as pool:
        batches=pool.map(sweep,range(4))
    rows=[batches[0][0][0]]+[batches[i%4][0][1+i//4] for i in range(25)]
    failed=[batches[0][1][0]]+[r for _,log in batches for r in log[1:]]
    write('sweep.csv',rows)
    write('failures.csv',failed)
    assert len(failed)==1
