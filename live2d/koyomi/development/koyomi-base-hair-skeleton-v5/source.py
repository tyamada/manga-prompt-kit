import numpy as np,json,re,xml.etree.ElementTree as ET
from pathlib import Path
home=Path(__file__).resolve().parent
art=home.parent/'koyomi-base-hair-art-v1'
measure=json.loads((home.parent/'koyomi-base-hair-skeleton-v1/observations.json').read_text())
palette=json.loads((art/'palette.json').read_text())
names=list(palette)
def norm(p):return np.linalg.norm(p,axis=-1)
def at(p,n):
    l=np.r_[0,np.cumsum(norm(np.diff(p,axis=0)))]
    return np.stack([np.interp(np.linspace(0,l[-1],n),l,c) for c in p.T],1)
def sides(path):
    tok=re.findall('[A-Za-z]|-?[0-9.]+',path)
    a=np.array(tok[1:3],float);start=a.copy();i=3;parts=[]
    while tok[i]!='Z':
        if tok[i].isalpha():op=tok[i];i+=1
        count=dict(C=6,L=2,Q=4)[op]
        v=[a,*np.array(tok[i:i+count],float).reshape(-1,2)]
        i+=count;a=v[-1]
        t=np.linspace(0,1,90)[:,None]
        while len(v)>1:v=[p*(1-t)+q*t for p,q in zip(v,v[1:])]
        parts.append(v[0])
    if norm(start-a)>.001:parts.append(np.array([a,start]))
    j=1+np.argmax([v[-1,1] for v in parts[:-1]])
    return np.stack([at(np.concatenate(parts[:j]),33),at(np.concatenate(parts[j:])[::-1],33)])
def extract():
    axes=np.full((8,21,9,2),np.nan)
    edges=np.full((8,21,2,33,2),np.nan)
    for i in range(8):
        name='%03d'%(45*i);cam=measure['cameras'][name];o=[cam['cx'],cam['top']+115]
        groups={}
        def walk(g,M):
            for op,arg in re.findall(r'(\w+)\(([^)]*)\)',g.get('transform','')):
                p=list(map(float,arg.split()))
                if op=='translate':M=M@np.array([[1,0,p[0]],[0,1,(p+[0])[1]],[0,0,1]])
                elif op=='scale':M=M@np.diag([*p,1])
                elif op=='rotate':assert not any('data-lock' in v.attrib for v in g.iter())
            if 'data-lock' in g.attrib:
                d=g[1].get('d')
                groups.setdefault(g.get('data-lock'),[]).append((d,M))
            else:
                for v in g:walk(v,M)
        walk(ET.parse(art/'locks/all'/f'{name}.svg').getroot(),np.eye(3))
        for k,items in groups.items():
            j=names.index(k)
            path,M=items[-2 if i in [3,5] and len(items)>1 and items[-1][0].startswith('M171 44') else -1]
            e=(sides(path)@M[:2,:2].T+M[:2,2]-o)*[1,-1]
            # Keep winding consistent through mirrored poses.
            if np.sum((e[0,1:,0]-e[1,1:,0])*np.diff(e.mean(0)[:,1])-(e[0,1:,1]-e[1,1:,1])*np.diff(e.mean(0)[:,0]))<0:e=e[::-1]
            edges[i,j]=e
            axes[i,j]=(np.array(measure['curves'][k][name]['line'])-o)*[1,-1]
    return axes,edges
uv,edge=extract()
visible=np.isfinite(uv[:,:,0,0])
assert visible.sum()==131 and np.isfinite(edge[visible]).all()
def rot(y,p=0):
    t=np.deg2rad(y);b=np.deg2rad(p)
    c,s=np.cos(t),np.sin(t);u,v=np.cos(b)+0*t,np.sin(b)+0*t
    return np.stack([c,t*0,-s,-s*v,u,-c*v,s*u,v,c*u],-1).reshape(t.shape+(3,3))
R=rot(np.arange(8)*45)
def transform(m,x):return np.einsum('fij,f...j->f...i',m,x)

# Positive Y up, front +Z. Separate meridians for wide overlapping strips.
def periodic(values,y):
    eye=np.eye(8)
    slopes=np.linalg.solve(4*eye+np.roll(eye,1,0)+np.roll(eye,-1,0),
        3*(np.roll(values,-1,0)-np.roll(values,1,0)).reshape(8,-1)).reshape(values.shape)
    q=y/45;i=np.floor(q).astype(int)%8;j=(i+1)%8
    t=(q-np.floor(q)).reshape((-1,)+(1,)*(values.ndim-1))
    return values[i]+(values[j]-values[i])*t*t*(3-2*t)+t*(1-t)*((1-t)*slopes[i]-t*slopes[j])
# Geometry at each height is a nested circular section. Allow narrowing towards the crown.
order=np.array([6,5,4,3,2,0,1,7,8,9,10,11,12,20,18,16,13,14,15,17,19])
radius=(110+3.15*order)[:,None]
height=(116+1.22*order)[:,None]
nominal=np.deg2rad([-35,-22,0,27,46,-48,-38,48,38,-73,-63,73,63,260,239,214,192,168,146,121,100])[:,None]
def section(y):
    return radius*np.sqrt(np.maximum(.0001,1-(np.maximum(0,y)/height)**2))
def fit():
    yy=np.where(visible[...,None],uv[...,1],np.nanmedian(uv[...,1],0))
    # Monotone descending stations and a single head-fixed anchor.
    yy[:,:,0]=np.minimum(np.median(yy[:,:,0],0),height[:,0]-2)
    yy[:,13:,0]=height[13:,0]-.6
    for i in range(1,9):yy[:,:,i]=np.minimum(yy[:,:,i],yy[:,:,i-1]-2)
    rad=section(yy)
    phi=np.arange(8)[:,None,None]*np.pi/4
    goal=np.nan_to_num(uv[...,0])
    q=np.arcsin(np.clip(goal/rad,-1,1))
    def wrap(a):return np.arctan2(np.sin(a),np.cos(a))
    choices=np.stack([wrap(q+phi-nominal),wrap(np.pi-q+phi-nominal)])
    prior=np.where(visible[...,None],1.,0.)
    # Consider both inverse-projection branches over a complete revolution.
    bits=(np.arange(256)[:,None]>>np.arange(8))&1
    u=np.where(bits[:,:,None,None]==0,choices[0],choices[1])
    u*=prior[None]
    for _ in range(6):
        u=np.where(prior[None],u,.5*(np.roll(u,1,1)+np.roll(u,-1,1)))
    cost=(u*u+.7*(u-np.roll(u,1,1))**2+.45*(np.roll(u,-1,1)+np.roll(u,1,1)-2*u)**2).sum((1,3))
    theta=u[cost.argmin(0),:,np.arange(21)].transpose(1,0,2).copy()
    sample=np.linspace(-np.pi,np.pi,640)[:,None,None]
    rootCost=np.nansum((rad[:,:,0]*np.sin(sample-phi[:,:,0])-uv[:,:,0,0])**2,axis=1)
    root=wrap(sample[np.argmin(rootCost,axis=0),0,0]-nominal[:,0])
    root[13:]=0
    theta[:,:,0]=root
    # Optimise periodic bending, centreline bending and reprojection simultaneously.
    for n in range(260):
        a=theta+nominal-phi
        err=rad*np.sin(a)-goal
        weight=prior*1.9;weight[7,18]=45
        grad=weight*err*rad*np.cos(a)+90*theta
        grad+=300*(2*theta-np.roll(theta,1,0)-np.roll(theta,-1,0))
        d=np.diff(theta,2,axis=2)*610
        grad[:,:,:-2]+=d;grad[:,:,1:-1]-=2*d;grad[:,:,2:]+=d
        theta-=grad/(weight*rad**2+11500)
        theta[:,:,0]=root
    width=norm(edge[:,:,0]-edge[:,:,1])
    width=np.where(visible[:,:,None],width,np.nanmedian(width,0))
    # Keep angular paths on a consistent branch at the seam.
    return yy,theta+nominal,width
def xyz(h,a):
    r=section(h)
    return np.stack([r*np.sin(a),h,r*np.cos(a)],-1)
