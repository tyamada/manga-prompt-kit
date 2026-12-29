from surface import *
import ctypes as ct,subprocess,tempfile,csv
tmp=tempfile.TemporaryDirectory()
so=tmp.name+'/contact.so'
subprocess.run(['c++','-std=c++17','-O3','-shared','-fPIC','contact.cpp','-o',so],check=True)
lib=ct.CDLL(so)
def ptr(x):
    assert x.flags.c_contiguous
    return ct.c_void_p(x.ctypes.data)
lib.detect.restype=None
def sheet(m):
    a=m[:-1,:-1];b=m[1:,:-1];c=m[:-1,1:];d=m[1:,1:]
    return np.stack([a,b,c,b,d,c],axis=-2).reshape(-1,3,3)
def body(lift):
    # Shoulder pads and collar envelope in world coordinates.
    a,t=np.meshgrid(np.linspace(0,2*np.pi,33),np.linspace(0,np.pi,15))
    surfaces=[]
    for sign in [-1,1]:
        surfaces.append(np.stack([sign*(101+65*np.cos(t)),-207+lift+42*np.sin(t)*np.cos(a),52*np.sin(t)*np.sin(a)],-1))
    surfaces.append(np.stack([(36+9*t)*np.cos(a),-147-13*t+.31*lift,(40+8*t)*np.sin(a)],-1))
    return np.concatenate(list(map(sheet,surfaces)))
def ribbon_data():
    offset=[]
    for j in range(21):
        i=np.where(visible[:,j])[0]
        center=uv[i,j]
        b=np.arange(33)/4
        a=b.astype(int).clip(0,7)
        mid=center[:,a]+(b-a)[None,:,None]*np.diff(center,axis=1)[:,a]
        # Interpolate signed artwork offsets in image space, including hidden views.
        raw=edge[i,j]-mid[:,None]
        k=np.arange(720)
        off=np.stack([np.interp(k,i*90,col,period=720) for col in raw.reshape(len(i),-1).T],1)
        offset.append(off.reshape(720,2,33,2))
    return np.stack(offset,1)
def bands(x,angle,delta):
    b=np.arange(33)/4
    a=b.astype(int).clip(0,7)
    center=x[:,a]+(b-a)[None,:,None]*np.diff(x,axis=1)[:,a]
    outer=center[:,None]+delta@rot(angle)[:2]
    side=normalized(outer[:,0]-outer[:,1])
    side[:,0]=side[:,1];side[:,-1]=side[:,-2]
    return np.stack([outer[:,0]+.625*side,outer.mean(1),outer[:,1]-.625*side],2)
def support(root):
    p=V[F[3960]].mean(0)
    u=normalized(root-p)
    bend=normalized(np.array([0.,1.,0.])-u*u[1])
    return np.array([p,(p+root)/2+bend*np.sqrt(39**2-norm(root-p)**2/4),root])
def hits(hair,skin,coat):
    group=[*hair,skin,coat]
    pts=np.ascontiguousarray(np.concatenate(group),dtype='d')
    start=np.cumsum([0]+list(map(len,group)),dtype=np.int32)
    out=np.full((21,23,2),-1,np.int32)
    lib.detect(ptr(pts),ptr(start),23,ptr(out))
    return out
def write(filename,rows):
    with open(filename,'w') as fp:csv.writer(fp,lineterminator='\n').writerows(rows)
def export(name,x,faces):
    with open(name+'.obj','w') as f:
        for p in x:f.write('v %.10f %.10f %.10f\n'%tuple(p))
        for face in faces:f.write('f %d %d %d\n'%tuple(face+1))
def verify():
    model=np.load('clear.npz')
    q,L=model['q'],model['L']
    delta=ribbon_data()
    skin=np.ascontiguousarray(V[F])
    export('scalp',V,F)
    assert np.linalg.det(np.stack([skin[:,1]-skin[:,0],skin[:,2]-skin[:,0],skin.mean(1)],1)).sum()>0
    # Intersecting and separated control triangles.
    a=np.array([[[0.,0,0],[1,0,0],[0,1,0]]])
    assert hits([a]*21,a,a+5)[0,21,0]==0 and hits([a]*21,a,a+5)[0,22,0]<0
    err=norm(transform(R[:,:2],q[::90])-uv)
    assert np.nanmax(err)<.001 and np.isfinite(err).sum()==1179
    old=home.parent/'koyomi-base-hair-skeleton-v7'
    with (old/'lengths.csv').open() as fp:
        rest={(r['lock'],int(r['node'])):float(r['rest']) for r in csv.DictReader(fp)}
    assert len(rest)==168 and max(abs(L[j,k]-rest[n,k]) for j,n in enumerate(names) for k in range(8))<1e-8
    write('positions.csv',[['angle','id','node','error_px']]+[[45*i,names[j],k,err[i,j,k]] for i,j,k in np.argwhere(np.isfinite(err))])
    labels=names+['scalp','shoulders_collar']
    log=[['test','frame240','yaw','first','second','triangle1','triangle2']]
    checks=[['frame240','anchor_error','socket_gap','link_error','pierce','segment_error']]
    m=json.loads((old/'report.json').read_text())['turn']
    report=dict(points=1179,peak=float(np.nanmax(err)),step_v7=m['step'],second_v7=m['second'])
    for k,label in [(1,'step'),(2,'second'),(3,'third')]:
        d=norm(np.diff(np.concatenate([q,q[:k]]),k,axis=0))
        report[label]=float(d.max())
        if k<3:assert d.max()<report[label+'_v7']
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
    for f in range(1440):
        i=f//2;j=(i+1)%720;t=f%2*.5
        x=enforce((1-t)*q[i]+t*q[j],L)
        yaw=f/4
        mesh=bands(x,yaw,(1-t)*delta[i]+t*delta[j])
        tri=[sheet(row) for row in mesh]
        if f%180==0:
            for key,n,contour in extras:
                if key!=f//180:continue
                patch=mesh[n].copy()
                ab=contour@rot(yaw)[:2]
                z=mesh[n,:,1]@rot(yaw)[2]
                axis=normalized(ab[0]-ab[1])
                axis[0]=axis[1];axis[-1]=axis[-2]
                patch[:]=z[:,None,None]*rot(yaw)[2]+np.stack([ab[0]+.625*axis,ab.mean(0),ab[1]-.625*axis],1)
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
        # Same head coordinates, pitched with respect to the raised shoulders.
        out=hits(tri,skin[:0],coats[1]@rot(yaw,32*np.sin(np.deg2rad(yaw*2))))
        for a in np.flatnonzero(out[:,22,0]>=0):log.append(['lift',f,yaw,names[a],labels[22],*out[a,22]])
    np.savez_compressed('display.npz',offset=delta[::90],vertices=V,faces=F)
    write('contacts.csv',log);write('connection.csv',checks)
    write('lengths.csv',[['id','node','rest','min','max']]+[[n,k,L[j,k],lo[j,k],hi[j,k]] for j,n in enumerate(names) for k in range(8)])
    report['attachment']=dict(zip(checks[0][1:],np.max(np.asarray(checks[1:]),0)[1:].tolist()))
    for key,fn in dict(self=lambda r:r[3]==r[4],between=lambda r:r[3]!=r[4] and r[4] in names,scalp=lambda r:r[4]=='scalp',coat=lambda r:r[4]==labels[22] and r[0]=='turn',raised=lambda r:r[0]=='lift').items():
        rows=[r for r in log[1:] if fn(r)]
        report[key]=dict(times=len(set(r[1] for r in rows)),pairs=len(set(tuple(r[3:5]) for r in rows)))
    print(report,flush=True)
    (home/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    assert np.isfinite(list(report["attachment"].values())).all() and max(report['attachment'].values())<1e-6
if __name__=='__main__':verify()
