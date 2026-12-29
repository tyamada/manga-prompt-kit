"""Koyomi v3: batch FK, volume tests and deformable fitted clothing."""
from pathlib import Path
import numpy as np
import json, itertools, csv
root=Path(__file__).resolve().parent
D=json.loads((root.parent/'koyomi-base-skeleton-v2/skeleton.json').read_text())
N=D['nodes']
V=np.asarray
I=np.eye(3)
norm=lambda x:np.linalg.norm(x,axis=-1)
def dot(m,v):return (m@V(v)[...,None])[...,0]
def rot(axis,degrees):
    x,y,z=axis
    k=V([[0.,-z,y],[z,0.,-x],[-y,x,0.]])
    a=np.deg2rad(degrees)[...,None,None]
    return I+np.sin(a)*k+(1-np.cos(a))*(k@k)
def fk(pose):
    count=len(next(iter(pose.values())))
    p={};r={};identity=np.broadcast_to(I,(count,3,3))
    for k,n in N.items():
        par=n['parent'];m=r.get(par,identity)
        p[k]=p.get(par,0)+m@V(n['local'])
        if k in pose:
            for axis,values in zip(n['axes'],pose[k].T,strict=True):
                assert values.min()>=axis['min']-1e-6 and values.max()<=axis['max']+1e-6,(k,axis['label'],values.min(),values.max())
                m=m@rot(axis['axis'],values)
        r[k]=m
    return p,r
def both(spec):
    return {k+side:v for side in ('.R','.L') for k,v in spec.items()}
def trajectory(goal,t):
    return {k:V(t)[:,None]*V(v) for k,v in goal.items()}
def volume(p,r):
    parts={}
    def add(g,center,radius):
        parts.setdefault(g,[]).append((center,radius))
    def chain(g,j,k,values):
        for u,rad in values:add(g,p[j]*(1-u)+p[k]*u,rad)
    def strip(g,k,y,z,radius,x):
        for dx in [-x,0,x]:add(g,p[k]+r[k]@V([dx,y,z]),radius)
    add('Head',p['Skull'],94)
    add('Head',p['Head']+r['Head']@V([0,16,14]),64)
    strip('Torso','Thorax',-14,14,54,32)
    strip('Torso','Chest',0,2,68,22)
    strip('Torso','Spine',12,0,65,17)
    strip('Torso','Waist',49,3,68,29)
    strip('Belt','Pelvis',12,1,80,46)
    for s in ['.R','.L']:
        def limb(g,a,b,values):chain(g+s,a+s,b+s,values)
        limb('Upper','Shoulder','Elbow',[(u,rad) for u,rad in zip([.18,.36,.54,.72,.9],[31,31,31,29,27])])
        limb('Fore','Elbow','Wrist',[(0,26),(.22,29),(.44,28),(.66,24),(.85,21),(1,18)])
        limb('Hand','Wrist','Palm',[(.55,23),(1,29)])
        for f in ['Thumb','Index','Middle','Ring','Little']:
            for j,w in [('Base',10),('Prox',9),('Dist',8),('Tip',7)]:add('Hand'+s,p[f+j+s],w)
        limb('Thigh','Hip','Knee',[(.1,65),(.26,64),(.43,56),(.6,51),(.76,45),(.91,41)])
        limb('Shin','Knee','Ankle',[(0,40),(.16,42),(.32,43),(.49,40),(.65,33),(.82,26),(1,23)])
        limb('Foot','Ankle','Heel',[(.35,29),(.7,35)])
        limb('Foot','Heel','Toe',[(u,33) for u in [.16,.34,.52,.7,.86]])
    return parts
def category(a,b):
    base=lambda k:k.split('.')[0]
    A,B=base(a),base(b)
    if A==B=='Head' or {A,B}=={'Belt','Torso'}:return
    arm={'Upper','Fore','Hand'};leg={'Thigh','Shin','Foot'}
    if A in arm and B in arm and a[-1]==b[-1] and {A,B}!={'Upper','Hand'}:return
    if A in leg and B in leg and a[-1]==b[-1] and {A,B}!={'Thigh','Foot'}:return
    if {A,B}=={'Thigh','Belt'}:return
    return True
def gaps(parts):
    result={}
    for a,b in itertools.combinations(parts,2):
        if not category(a,b):continue
        x,s=zip(*parts[a]);y,t=zip(*parts[b])
        x=np.stack(x,axis=1);y=np.stack(y,axis=1)
        # Reject distant sets before pairwise sampled sphere tests.
        sep=np.maximum(x.min(1)-y.max(1),y.min(1)-x.max(1)).max(1)-max(s)-max(t)
        if sep.min()>8:continue
        d=norm(x[:,:,None,:]-y[:,None,:,:])-V(s)[:,None]-V(t)
        # Hip socket sphere is embedded in the belt; its overlap with the abdomen is a seam.
        if a=='Torso' and b.startswith('Thigh'):d=d[:,:,1:]
        result[a+'/'+b]=d.min((1,2))
    return result
def tests(spec,t):
    p,r=fk(trajectory(spec,t))
    return gaps(volume(p,r))
