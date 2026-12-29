from render import *
def verify():
    frames,L,h,patches,theta=load_scene()
    back=np.load('response.npz')['back']
    # Independently check depth ordering at 225 degrees, including a failing inward perturbation.
    f=900;m=view[f]
    ix=next(i for i,(k,j,e) in enumerate(extras) if k==5 and j==18)
    cap=patches[ix]
    raw=extra_mesh(h[f,18]-back[f,:,None],225,extras[ix][2])
    others=np.concatenate([sheet(row@m.T) for row in h[f]]+[V[F]@m.T])
    hull=span(sheet(cap@m.T),others)
    assert hull[1]<-1 and span(sheet(raw@m.T),others)[1]>150
    offset=-hull[1]+.05
    trial=forbidden(sheet(cap@m.T)-[0,0,offset],others)
    assert np.any((trial[:,0]<=0)&(trial[:,1]>=0))
    write('depth_test.csv',[['relative_yaw','max_screen_shift']]+[[angle,norm((cap-raw)@rot(225+angle)[:2].T).max()] for angle in [-45,-15,-5,0,5,15,45]])
    q=frames[::2]
    arm,raised_band=swing(frames[:,9],h[:,9],theta)
    assert np.max(norm(back[:,0]))<1e-7
    assert np.max(abs(norm(np.diff(arm,axis=1))-L[9]))<1e-7
    for k,n,e in extras:assert visible[k,n]
    skin=np.ascontiguousarray(V[F])
    export('scalp',V,F)
    assert np.linalg.det(np.stack([skin[:,1]-skin[:,0],skin[:,2]-skin[:,0],skin.mean(1)],1)).sum()>0
    # Intersecting and separated control triangles.
    a=np.array([[[0.,0,0],[1,0,0],[0,1,0]]])
    assert hits([a]*21,a,a+5)[0,21,0]==0 and hits([a]*21,a,a+5)[0,22,0]<0
    err=norm(transform(R[:,:2],q[::90])-uv)
    assert np.nanmax(err)<.001 and np.isfinite(err).sum()==1179
    old=home.parent/'koyomi-base-hair-skeleton-v17'
    with (old/'lengths.csv').open() as fp:
        rest={(r['id'],int(r['node'])):float(r['rest']) for r in csv.DictReader(fp)}
    assert len(rest)==168 and max(abs(L[j,k]-rest[n,k]) for j,n in enumerate(names) for k in range(8))<1e-8
    write('positions.csv',[['angle','id','node','error_px']]+[[45*i,names[j],k,err[i,j,k]] for i,j,k in np.argwhere(np.isfinite(err))])
    labels=names+['scalp','shoulders_collar']
    log=[['test','frame240','yaw','first','second','triangle1','triangle2']]
    checks=[['frame240','anchor_error','socket_gap','link_error','pierce','segment_error']]
    m=json.loads((old/'report.json').read_text())
    report=dict(points=1179,peak=float(np.nanmax(err)),step_v17=m['step'],second_v17=m['second'])
    for k,label in [(1,'step'),(2,'second'),(3,'third')]:
        d=norm(np.diff(np.concatenate([q,q[:k]]),k,axis=0))
        report[label]=float(d.max())
        if k<3:
            assert d.max()<=report[label+'_v17']+1e-8
            turn=arm[::2]
            report['raised_LR1_'+label]=float(norm(np.diff(np.concatenate([turn,turn[:k]]),k,axis=0)).max())
            assert report['raised_LR1_'+label]<=report[label+'_v17']+1e-8
    speed=norm(np.roll(q,-1,0)-q)
    accel=norm(np.roll(q,-1,0)+np.roll(q,1,0)-2*q)
    write('rotation.csv',[['yaw','max_step','max_second','worst_step_lock','worst_second_lock']]+[[i*.5,speed[i].max(),accel[i].max(),names[speed[i].max(1).argmax()],names[accel[i].max(1).argmax()]] for i in range(720)])
    # A deliberate crossing segment must be detected, including when it starts outside.
    control=np.array([[0.,150.,0.],[0.,0.,0.],[0.,-150.,0.]])
    assert lib.pierce(ptr(control),ptr(skin),len(skin))==1
    edges=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]])
    assert (np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2).all()
    coats=[body(0),body(48)]
    lo=L.copy();hi=L.copy()
    ribbon_data_cache=ribbon_data()
    for f in range(1440):
        x=frames[f];mesh=h[f]
        yaw=f/4;mat=view[f]
        tri=[sheet(row) for row in mesh]
        if f%180==0:
            raw=bands(x,yaw,ribbon_data_cache[f//2])
            assert np.max(norm((mesh-raw)[visible[f//180]]@mat[:2].T))<1e-6
            for (key,n,contour),patch in zip(extras,patches):
                if key!=f//180:continue
                original=extra_mesh(raw[n],yaw,contour)
                assert norm((patch-original)@mat[:2].T).max()<1e-6
                tri[n]=np.concatenate([tri[n],sheet(patch)])
        if f==1080:
            ids=np.arange(mesh.size//3).reshape(21,33,3,1)
            export('bands270',mesh.reshape(-1,3),np.concatenate([sheet(v.repeat(3,axis=2))[:,:,0] for v in ids]))
        mat=rot(yaw)
        if f%180==0:
            visible_key=visible[f//180]
            projected=mesh[visible_key,:,1]@rot(yaw)[:2].T
            assert norm(projected-edge[f//180,visible_key].mean(1)).max()<1e-6
        joint=support(x[13,0])
        anchor=(skin[3960]@mat.T).mean(0)
        recovered=anchor+39*normalized(np.diff(joint@mat.T,axis=0)).sum(0)
        seg=norm(np.diff(x,axis=1))
        lo=np.minimum(lo,seg);hi=np.maximum(hi,seg)
        assert norm(mesh[13,0,1]-joint[2])<1e-8
        checks.append([f,norm(anchor@mat-joint[0]),norm(recovered-x[13,0]@mat.T),abs(norm(np.diff(joint,axis=0))-39).max(),lib.pierce(ptr(joint),ptr(skin),len(skin)),abs(seg-L).max()])
        out=hits(tri,skin,coats[0]@mat)
        for a,b in np.argwhere(out[...,0]>=0):log.append(['turn',f,yaw,labels[a],labels[b],*out[a,b]])
        tri=pose_at(h,patches,raised_band[f],f,1.,raised[f])
        up=hits(tri,skin,coats[1]@raised[f])
        for a,b in np.argwhere(up[...,0]>=0):
            log.append(['lift',f,yaw,labels[a],labels[b],*up[a,b]])
    write('contacts.csv',log);write('connection.csv',checks)
    write('lengths.csv',[['id','node','rest','min','max']]+[[n,k,L[j,k],lo[j,k],hi[j,k]] for j,n in enumerate(names) for k in range(8)])
    report['attachment']=dict(zip(checks[0][1:],np.max(np.asarray(checks[1:]),0)[1:].tolist()))
    for key,fn in dict(self=lambda r:r[3]==r[4],between=lambda r:r[3]!=r[4] and r[4] in names,scalp=lambda r:r[4]=='scalp',coat=lambda r:r[4]==labels[22] and r[0]=='turn',raised=lambda r:r[0]=='lift' and r[4]==labels[22]).items():
        rows=[r for r in log[1:] if fn(r) and (key=="raised" or r[0]=="turn")]
        report[key]=dict(times=len(set(r[1] for r in rows)),pairs=len(set(tuple(r[3:5]) for r in rows)))
    with (old/'contacts.csv').open() as fp:before=list(csv.reader(fp))[1:]
    targets=[('turn','F1','F2'),('turn','SL1','B7'),('turn','B4','scalp'),('lift','LR1','scalp'),('turn','B4','B6'),('turn','B5','B6'),('turn','B6','B7'),('lift','F1','LR1'),('turn','B6','scalp'),('turn','B4',labels[22]),('lift','LR1',labels[22])]
    targets=[(test,a,b) for test in ('turn','lift') for a,b in [('F5','scalp'),('F1','scalp'),('B7','scalp'),('F4','scalp'),('B1','B7'),('F2','F5'),('F3','F4'),('F3','SL2'),('F5','B3'),('F5','B6'),('F5','LR2'),('LL1','B7'),('F4','B7'),('F4','B8'),('F1','B8'),('F1','F4'),('F1','LL1'),('F2','B8'),('F2','F3'),('F3','SL1'),('F4','LL2'),('F4','SL1'),('F5','LL2'),('SL1','LL1'),('SL2','B8'),('B4','B7'),('F1','B7'),('F2','B7'),('F3','B7'),('F2','F4'),('F5','B7'),('LL2','B7'),('B7','B8'),('F4','LL1'),('F4','SL2'),('LL1','LL2'),('SL2','LL1'),('SL2','LL2'),('B6','B8'),('F1','SL1'),('SL1','scalp'),('SL2','scalp'),('SL1','LL2'),('LL1','B8'),('F2','SR2'),('SL1','SL2'),('LL1','scalp'),('LL2','scalp')]]+targets
    comparison=[['test','id','other','before','after']]
    for key in targets:
        counts=[sum((r[0],r[3],r[4])==key for r in data) for data in (before,log[1:])]
        comparison.append([*key,*counts])
    from collections import Counter
    old_count=Counter((r[0],r[3],r[4]) for r in before)
    now=Counter((r[0],r[3],r[4]) for r in log[1:])
    diffs=[['test','first','second','before','after','change']]
    for key in sorted(set(old_count)|set(now)):
        ref=key
        if old_count[ref]!=now[key]:diffs.append([*key,old_count[ref],now[key],now[key]-old_count[ref]])
    write('changes.csv',diffs)
    report['lift_max_degrees']=float(np.rad2deg(theta.max()))
    report['b6_main_max_shift']=float(norm(back).max())
    report['b6_cover_max_shift']=max(float(norm(patch-extra_mesh(h[180*k,n]-back[180*k,:,None],45*k,e)).max()) for (k,n,e),patch in zip(extras,patches) if n==18)
    for label,p in [('primary',h)]:
        v=p[::2]
        report[label]=[float(norm(np.diff(np.concatenate([v,v[:n]]),n,axis=0)).max()) for n in (1,2)]
    assert report['primary'][0]<2.733 and report['primary'][1]<1.8
    report['cover_inward_clearance']=float(-hull[1])
    print(comparison)
    write('targets.csv',comparison)
    print(report,flush=True)
    (home/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    assert np.isfinite(list(report["attachment"].values())).all() and max(report['attachment'].values())<1e-6
    assert not any(r[1]==1260 and r[3]=='B4' and r[4]=='shoulders_collar' for r in log)
    assert all(r[-1]==0 for r in comparison[1:]) and not report["raised"]["times"] and not report["coat"]["times"]
if __name__=='__main__':verify()
