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


def sample(keys,deg):
    count=len(keys)
    u=np.asarray(deg)*(count/360)
    j=np.floor(u).astype(int)
    t=(u-j).reshape((-1,)+(1,)*(keys.ndim-1))
    eye=np.eye(count)
    deriv=np.linalg.solve(4*eye+np.roll(eye,1,0)+np.roll(eye,-1,0),
        3*(np.roll(keys,-1,0)-np.roll(keys,1,0)).reshape(count,-1)).reshape(keys.shape)
    i=j%count;k=(j+1)%count
    return keys[i]+(keys[k]-keys[i])*t*t*(3-2*t)+t*(1-t)*((1-t)*deriv[i]-t*deriv[k])
# Allocate clearance from measured lateral reach within each family.
reach=np.nanmax(abs(uv[...,0]),axis=(0,2))
rank=np.argsort(np.argsort(reach+np.repeat([14,0,4,12],[5,4,4,8])))
radius=(108+3.3*rank)[:,None]
height=(115+1.16*rank)[:,None]
def space(u,a):
    lat=np.maximum(u,0)/height
    r=radius*np.cos(lat)
    return np.stack([r*np.sin(a),np.minimum(0,u)+height*np.sin(lat),r*np.cos(a)],-1)
def arc(y):return np.minimum(0,y)+height*np.arcsin(np.clip(y/height,0,.9996))
