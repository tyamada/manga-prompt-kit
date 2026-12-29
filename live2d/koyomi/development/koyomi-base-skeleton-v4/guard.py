"""Pose-space constraints for the new Koyomi base. Batch arrays in degrees."""
import sys
from pathlib import Path
here=Path(__file__).resolve().parent
v3=here.parent/'koyomi-base-skeleton-v3'
sys.path.insert(0,str(v3))
from engine import *
from cloth import garment as old_cloth, audit
from fitted import garment
from report import contacts as base_contacts

names=[k for k,n in N.items() if n['axes']]
axes=[(k,a) for k in names for a in N[k]['axes']]
lo,hi=V([[a['min'],a['max']] for k,a in axes]).T
fingers=['Thumb','Index','Middle','Ring','Little']
sides=['.R','.L']
def columns(prefixes,side=''):
    return V([k.endswith(side) and k.split('.')[0].startswith(tuple(prefixes)) for k,a in axes])
def unpack(x):
    return dict(zip(names,np.split(x,np.cumsum([len(N[k]['axes']) for k in names])[:-1],axis=1)))
def pack(pose):
    x=np.zeros((len(next(iter(pose.values()))),len(axes)))
    for k,v in unpack(x).items():
        if k in pose:v[:]=pose[k]
    return x
def finger_gap(p,s):
    chains=[]
    for f in fingers:
        a=np.stack([p[f+k+s] for k in ['Base','Prox','Dist','Tip']],1)
        chains.append(np.concatenate([a,(a[:,1:]+a[:,:-1])*.5],1))
    d=[norm(a[:,:,None]-b[:,None]).min((1,2))-12 for a,b in itertools.combinations(chains,2)]
    # Distal phalanges curling through the palm
    d.extend(norm(a[:,2:4]-p['Palm'+s][:,None]).min(1)-22 for a in chains)
    return np.min(d,0)
def body(p,r):
    b=volume(p,r)
    for s in sides:
        b['Foot'+s].append((p['Toe'+s],18))
    g=gaps(b)
    for s in sides:
        for a,h in [('Upper','Fore'),('Thigh','Shin')]:
            x=b[a+s][:3];y=b[h+s][3:]
            g[a+s+'/'+h+s]=np.min([norm(u-v)-i-j for u,i in x for v,j in y],0)
    return b,g
def contacts(mesh,b):
    hits=base_contacts(mesh,b)
    for s in sides:
        for k,targets in [('pants'+s,['Fore.R','Fore.L','Head']),('sleeve'+s,['Thigh.R','Thigh.L','Shin.R','Shin.L']),('shirt',['Shin'+s,'Foot'+s])]:
            a=mesh[k].reshape(len(mesh[k]),-1,3)
            lower=a.min(1);upper=a.max(1)
            for target in targets:
                best=np.full(len(a),np.inf)
                for c,radius in b[target]:
                    mask=np.maximum(lower-c,c-upper).max(1)<radius+5
                    if mask.any():
                        best[mask]=np.minimum(best[mask],norm(a[mask]-c[mask,None]).min(1)-radius)
                hits[k+'/'+target]=best
    return hits

def inspect(x,legacy=False):
    pose=unpack(x)
    p,r=fk(pose)
    b,g=body(p,r)
    mesh=old_cloth(p,r,True) if legacy else garment(p,r)
    hits=contacts(mesh,b)
    metrics={'body':np.min(list(g.values()),0),'cloth':np.min(list(hits.values()),0)}
    issues={k:v<0 for k,v in (g|hits).items()}
    for s in sides:
        metrics['digits'+s]=finger_gap(p,s)
        issues['digits'+s]=metrics['digits'+s]<0
    z=[]
    for k,m in mesh.items():
        a=audit(m,ref[k])
        if not np.isfinite(a).all():raise ValueError(k)
        z.append(a)
        issues[k]=(a[:,0]<.50)|(a[:,1]>1.65)|(a[:,2]>0)
    t=np.stack(z)
    metrics.update(short=t[:,:,0].min(0),long=t[:,:,1].max(0),reverse=t[:,:,2].sum(0))
    assert np.allclose(mesh['shirt'][:,-1],mesh['belt'][:,0])
    return metrics,{k:v for k,v in issues.items() if v.any()}
ref=old_cloth(*fk(unpack(np.zeros((1,len(axes))))),True)
def affected(k):
    a=np.zeros(len(axes),bool)
    for part in k.split('/'):
        s=part[-2:] if '.' in part else ''
        group=part.split('.')[0]
        if group=='digits':a|=columns(fingers,s)
        if group in ('Hand','Fore','Upper','sleeve'):a|=columns(['Clavicle','Shoulder','Elbow','Wrist'],s)
        if group in ('Thigh','Shin','Foot','pants'):a|=columns(['Hip','Knee','Ankle','Ball'],s)
        if group in ('Head',):a|=columns(['Neck','Head'])
        if group in ('shirt','belt','Torso','Belt'):
            a|=columns(['Waist','Spine','Chest','Thorax'])
            if '/' not in k:a|=columns(['Hip'])
    return a
def solve(x):
    x=np.array(x,dtype=float,copy=True)
    if x.ndim!=2 or x.shape[1]!=len(axes) or not np.isfinite(x).all() or ((x<lo)|(x>hi)).any():
        raise ValueError('expected rows of 104 finite angles within axis limits')
    original=x.copy()
    # Finger clearance is invariant to wrist and all ancestor transforms.
    for s in sides:
        ix=columns(fingers,s)
        todo=np.arange(len(x))
        for i in range(14):
            p,_=fk(unpack(x[todo]))
            todo=todo[finger_gap(p,s)<0]
            if not len(todo):break
            spread=ix & V([a["label"]=="開閉" for k,a in axes])
            x[np.ix_(todo,spread if i<3 else ix)]*=.65 if i<12 else 0
        changed=np.flatnonzero((x[:,ix]!=original[:,ix]).any(1))
        if len(changed):
            upper=original[changed][:,ix]
            for _ in range(4):
                candidate=x[changed].copy()
                candidate[:,ix]=(candidate[:,ix]+upper)*.5
                p,_=fk(unpack(candidate))
                ok=finger_gap(p,s)>=0
                x[np.ix_(changed[ok],ix)]=candidate[ok][:,ix]
                upper[~ok]=candidate[~ok][:,ix]
    target=x.copy()
    todo=np.arange(len(x))
    for i in range(17):
        _,bad=inspect(x[todo])
        if not bad:
            changed=np.flatnonzero((x!=target).any(1))
            if len(changed):
                upper=target[changed]
                for _ in range(4):
                    candidate=.5*(x[changed]+upper)
                    _,issues=inspect(candidate)
                    ok=np.ones(len(changed),bool)
                    for v in issues.values():ok[v]=False
                    x[changed[ok]]=candidate[ok]
                    upper[~ok]=candidate[~ok]
            return x
        change=np.zeros_like(x[todo],bool)
        for k,mask in bad.items():change[mask]|=affected(k)
        active=np.any(list(bad.values()),0)
        todo=todo[active]
        mask=change[active]
        if i>=9:mask[:]=columns(['Waist','Spine','Chest','Thorax','Neck','Head','Clavicle','Shoulder','Elbow','Wrist','Hip','Knee','Ankle','Ball'])
        x[todo]*=np.where(mask,.80 if i<9 else (.55 if i<15 else 0),1.)
    raise RuntimeError('unresolved pose')
