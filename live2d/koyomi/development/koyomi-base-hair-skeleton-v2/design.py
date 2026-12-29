"""Koyomi hair v2. Only line observations and head reference pixels are fit inputs."""
from pathlib import Path
import json,csv,base64,hashlib
import numpy as np
A=np.asarray
home=Path(__file__).resolve().parent
v1=home.parent/'koyomi-base-hair-skeleton-v1'
art=home.parent/'koyomi-base-hair-art-v1'
def load(f):return json.loads(f.read_text())
def dump(name,x):(home/name).write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def table(name,rows):
    with (home/name).open('w',encoding='utf-8-sig') as f:csv.writer(f,lineterminator='\n').writerows(rows)
obs=load(v1/'observations.json')
cam=obs['cameras'];curves=obs['curves'];pal=load(art/'palette.json')
angles=list(cam);ids=list(pal)
def camera(a):
    c=np.cos(np.deg2rad(float(a)));s=np.sin(np.deg2rad(float(a)))
    return A([[c,0,-s],[0,-1,0],[s,0,c]])
def origin(a):return A([cam[a]['cx'],cam[a]['top']+115])
def proj(p,a):return p@camera(a)[:2].T+origin(a)
def norm(x):return np.linalg.norm(x,axis=-1)
def unit(x):return x/np.maximum(norm(x)[...,None],1e-12)
center=A([0.,-4.,0.]);radii=A([94.,119.,107.])
def gap(p):
    a=(p-center)/radii
    v=np.diff(a,axis=-2)
    q=a[...,:-1,:]
    t=np.clip(-(q*v).sum(-1)/np.maximum((v*v).sum(-1),1e-15),0,1)
    return norm(q+t[...,None]*v).min(-1)
def outside(p,r=1.04):
    z=(p-center)/radii
    for j in range(10):
        a=z[...,:-1,:];d=np.diff(z,axis=-2)
        t=np.clip(-(a*d).sum(-1)/np.maximum((d*d).sum(-1),1e-15),0,1)
        q=a+t[...,None]*d
        delta=np.maximum(r-norm(q),0)[...,None]*unit(q)
        if np.max(abs(delta))<1e-8:break
        z[...,:-1,:]+=delta*.6;z[...,1:,:]+=delta*.6
    return center+z*radii
D=np.diff(np.eye(9),2,axis=0)
def common(k):
    # Jointly estimate the nine 3D positions with robust losses and curvature prior.
    C=[];Y=[];W=[]
    for a,o in curves[k].items():
        C.extend(camera(a)[:2]);Y.extend((A(o['line'])-origin(a)).T)
        w=(.85+.15*A(o['solo']))*((2.0 if k[0]=="B" else 1.2) if a in ['000','180'] else 1)
        W.extend([w,w])
    c,y,w=map(A,(C,Y,W))
    u=w
    for i in range(16):
        p=A([np.linalg.lstsq(c*np.sqrt(t[:,None]),v*np.sqrt(t),rcond=None)[0] for t,v in zip(u.T,y.T)])
        u=w/np.sqrt(1+((c@p.T-y)/24)**2)
    if k[0]=='B':
        group=min(int(k[1]),9-int(k[1]))
        depth=[0,24,53,88,115][group]
        p[:,2]=np.minimum(p[:,2],np.interp(np.arange(9),[0,1,3,5,8],[20,-.35*depth,-depth,-depth,-.5*depth]))
    elif k[0]=='F':p[:,2]=np.maximum(p[:,2],40)
    elif k[0]=='S':p[:,2]=np.maximum(p[:,2],36)
    return np.linalg.solve(np.eye(9)+.13*D.T@D,p)
def rebuild():
    p={k:common(k) for k in ids}
    for k in ['SR1','SR2','LR1','LR2','B1','B2','B3','B4']:
        j='B'+str(9-int(k[1])) if k[0]=='B' else k[0]+'L'+k[2]
        rev=A([-1,1,1]);av=(p[k]+rev*p[j])/2
        p[k]=.68*p[k]+.32*av;p[j]=.68*p[j]+.32*rev*av
    return {k:outside(q) for k,q in p.items()}
def fit_views(rest):
    # 3D keys, not post-projection offsets. Neighbour terms regularise the unobserved depth.
    pairs=[(k,a) for k in ids for a in curves[k]]
    base=A([rest[k] for k,a in pairs])
    frame=A([camera(a) for k,a in pairs])
    uv=A([A(curves[k][a]['line'])-origin(a) for k,a in pairs])
    left=[];right=[]
    for i,(k,a) in enumerate(pairs):
        for out,step in [(left,-45),(right,45)]:
            key=(k,'%03d'%((int(a)+step)%360))
            out.append(pairs.index(key) if key in pairs else i)
    def to_head(x):return x@frame
    def to_view(x):return x@frame.transpose(0,2,1)
    ref=to_view(base)
    target=ref.copy();target[:,:,:2]=uv
    length=norm(np.diff(base,axis=1))
    # Solve the two depth roots for rays crossing the expanded head.
    origin3=(to_head(target*[1,1,0])-center)/radii
    ray=frame[:,None,2,:]/radii
    aa=(ray*ray).sum(2);bb=(origin3*ray).sum(2)
    disc=bb**2-aa*((origin3**2).sum(2)-1.07**2)
    roots=np.sqrt(np.maximum(0,disc))
    sign=np.sign(np.mean(ref[:,2:6,2],1))[:,None]
    for index,(key,a) in enumerate(pairs):
        if key[0]!='B' and int(a) in [0,45,315]:sign[index]=1
        if key[0]=='B' and int(a) in [135,180,225]:sign[index]=1
    limit=(-bb+sign*roots)/aa
    near=(disc>0)&(sign*(limit-ref[:,:,2])>0)
    target[:,:,2]=np.where(near,limit,ref[:,:,2])
    p=to_head(target)
    fair=np.linalg.inv(np.eye(9)+.022*D.T@D)
    for i in range(100):
        q=to_view(p)
        change=(target-q)*[.66,.66,.026]
        change[:,:,2]+=.035*to_view((p[left]+p[right])/2-p)[:,:,2]
        p+=to_head(change)
        p=fair@p
        edges=np.diff(p,axis=1)
        delta=unit(edges)*(norm(edges)-length)[...,None]*.095
        p[:,:-1]+=delta;p[:,1:]-=delta
        p=outside(p)
    return dict(zip(pairs,p))
def diagnostic(p,views):
    old={(r['id'],r['angle'],int(r['point'])):float(r['error_px']) for r in csv.DictReader((v1/'projection.csv').open(encoding='utf-8-sig'))}
    rows=[]
    for (k,a),line in views.items():
        dst=A(curves[k][a]['line'])
        for i,(e0,e) in enumerate(zip(norm(proj(p[k],a)-dst),norm(proj(line,a)-dst))):
            rows.append((k,a,i,old[k,a,i],e0,e))
    for label,sub in [('all',rows),('B',[r for r in rows if r[0][0]=='B'])]+[(a,[r for r in rows if r[0].startswith('B') and r[1]==a]) for a in angles]:
        arr=A([r[3:] for r in sub]);print(label,len(sub),np.round(arr.mean(0),2),np.round(arr.max(0),1))
    print('B6',next(r for r in rows if r[:3]==('B6','315',7)))
    print('worst',max(rows,key=lambda r:r[-1]))
    print('gaps',min(gap(l) for l in views.values()),'lengths',np.percentile([norm(np.diff(l,axis=0)) for l in views.values()],[0,50,100]))
    return rows
if __name__=='__main__':
    p=rebuild();diagnostic(p,fit_views(p))
