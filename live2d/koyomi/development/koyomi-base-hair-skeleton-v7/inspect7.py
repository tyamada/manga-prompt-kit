from audit import *
import base64
def table(name,rows):
    with open(name+'.csv','w') as f:csv.writer(f,lineterminator='\n').writerows(rows)
def baseline(n):
    path=home.parent/f'koyomi-base-hair-skeleton-v{n}'/'positions.csv'
    with path.open() as fp:
        return {(r['id'],int(r['angle']),int(r['node'])):float(r['error_px']) for r in csv.DictReader(fp)}
def segmentdist(x):
    # Closest non-neighbouring links within a strand, including endpoint cases.
    i,j=np.triu_indices(x.shape[-2]-1,2)
    a=x[...,i,:];b=x[...,j,:]
    d=x[...,i+1,:]-a;e=x[...,j+1,:]-b
    dot=lambda a,b:(a*b).sum(-1)
    w=a-b;aa=dot(d,d);ab=dot(d,e);bb=dot(e,e);c=dot(w,d);h=dot(w,e)
    s=np.clip((ab*h-bb*c)/np.maximum(aa*bb-ab**2,1e-15),0,1)
    t=np.clip((h+ab*s)/bb,0,1);s=np.clip((ab*t-c)/aa,0,1)
    return norm(w+s[...,None]*d-t[...,None]*e).min(-1)
def project(x):
    v5=baseline(5);v6=baseline(6)
    assert v5.keys()==v6.keys() and len(v6)==1179
    rows=[['id','angle','node','artX','artY','x','y','z','v5_px','v6_px','error_px','target']]
    pts=transform(R,x[:-1:90])
    e=norm(pts[...,:2]-uv)
    for i,j,k in np.argwhere(np.isfinite(e)):
        key=names[j],int(i*45),int(k)
        cam=measure['cameras'][str(i*45).zfill(3)]
        o=np.array([cam['cx'],cam['top']+115])
        rows.append([*key,*np.round(o+uv[i,j,k]*[1,-1],5),*np.round(o+pts[i,j,k,:2]*[1,-1],6),round(pts[i,j,k,2],6),v5[key],v6[key],round(e[i,j,k],9),int(v6[key]>v5[key]+.001)])
    selected=[r for r in rows[1:] if r[-1]]
    assert len(selected)==387 and all(r[-2]<min(r[-3],r[-4]) for r in selected)
    table('positions',rows);table('target387',[rows[0],*selected])
    stats={'n':len(selected),'before':float(np.mean([r[-3] for r in selected])),'peakBefore':max(r[-3] for r in selected),'maxAll':float(np.nanmax(e))}
    counts=[sum(row[1]==i*45 for row in selected) for i in range(8)]
    return stats,counts,[[i[0],i[1],i[2],i[-3]] for i in sorted(selected,key=lambda item:-item[-3])]
def encode(v):
    assert np.isfinite(v).all() and abs(v).max()<500
    return base64.b64encode(np.rint(v*64).astype('<i2').tobytes()).decode()
def run():
    report={};clips={}
    segments=[['test','lock','node','rest','minimum','maximum','max_abs_error','ratio']]
    anchors=[['test','time','fix_x','fix_y','fix_z','fix_drift','socket_gap','first_link','second_link','surface_radius','tip_radius']]
    for k,y,p,r,l,v in tests():
        d=np.load(k+'.npz')
        q=d['nodes'];m=rot(y,p)
        if k=='turn':
            report['positions'],counts,selection=project(q)
        allx=np.empty((1441,21,9,3));allx[::2]=q;allx[1::2]=pose(mids(q),L)
        lengths=norm(np.diff(allx,axis=2))
        deviation=abs(lengths-L).max(0)
        for j,key in enumerate(names):
            for n in range(8):
                z=lengths[:,j,n]
                segments.append([k,key,n,L[j,n],z.min(),z.max(),deviation[j,n],z.max()/z.min()])
        ys=np.interp(np.arange(1441)*.5,np.arange(721),y)
        ps=np.interp(np.arange(1441)*.5,np.arange(721),p)
        mat=rot(ys,ps)
        local=bridge(allx[:,13,0]);global_b=transform(mat,local)
        global_x=transform(mat,allx[:,13])
        # Reconstruct forward from each link direction at its declared length.
        linkdirs=unit(np.diff(global_b,axis=1))
        reconstructed=transform(mat,np.tile(anchor,(len(mat),1)))[:,None]+link*np.cumsum(linkdirs,axis=1)
        fix=transform(mat.transpose(0,2,1),global_b[:,0])
        drift=norm(fix-anchor)
        seam=norm(reconstructed[:,1]-global_x[:,0])
        bl=norm(np.diff(global_b,axis=1))
        depth=norm(closest(local/scalp)[0])
        values=np.column_stack([np.arange(len(mat))/240,fix,drift,seam,bl,depth])
        anchors.extend([[k,*row] for row in values])
        distance=segmentdist(allx).min()
        b1=segmentdist(np.concatenate([local[:,:2],allx[:,13]],axis=1)).min()
        assert max(seam.max(),drift.max(),deviation.max(),abs(bl-link).max())<1e-8
        assert depth.min()>=1-1e-10 and head(allx).min()>=1 and min(distance,b1)>0.001
        assert d['mid'].max()<1e-6 and d['post'].max()<1e-6
        assert norm(q[0]-q[-1]).max()<.001
        report[k]=dict(segError=float(deviation.max()),fixDrift=float(drift.max()),joinGap=float(seam.max()),linkError=float(abs(bl-link).max()),scalp=float(depth.min()),B1self=float(b1),self=float(distance),step=float(norm(np.diff(q,axis=0)).max()),second=float(norm(np.diff(q,2,axis=0)).max()),pre=int((d['pre']>0).any(1).sum()),post=int((d['post']>1e-6).any(1).sum()))
        print(k,report[k],flush=True)
        idx=np.arange(0,721,4)
        if k=='turn':idx=np.union1d(idx,np.arange(0,721,90))
        cloth=np.array([np.concatenate([g.reshape(-1,3) for g in clothes(i/120,r[i],l[i],v[i])]) for i in idx])
        clips[k]=dict(t=idx.tolist(),coord=encode(q[idx]),connector=encode(local[2*idx]),cloth=encode(cloth),angles=np.column_stack([y,p])[idx].round(4).tolist())
    table('lengths',segments);table('attachment',anchors)
    Path('report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    payload=[palette,clips,L.round(6).tolist(),measure['cameras'],measure['curves'],counts,selection,report]
    Path('viewer.js').write_text('const [palette,clips,lengths,cameras,original,counts,targets,report]='+json.dumps(payload,separators=(',',':'))+';\n')
if __name__=='__main__':run()
