"""Read the authored hair outlines only. No old rig/mesh inputs."""
from pathlib import Path
import numpy as np
from PIL import Image
import xml.etree.ElementTree as ET
import re,json,csv,hashlib
root=Path(__file__).resolve().parent
art=root.parent/'koyomi-base-hair-art-v1'
pal=json.loads((art/'palette.json').read_text())
dirs=[f'{i:03}' for i in range(0,360,45)]
A=np.asarray
def save(file,obj):
    (root/file).write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def table(file,rows):
    with (root/file).open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerows(rows)
def bez(p):
    p=A(p,float);t=np.linspace(0,1,101)[:,None]
    while len(p)>1:p=[(1-t)*u+t*v for u,v in zip(p,p[1:])]
    return p[0]
def resample(p,n):
    p=A(p)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    return np.stack([np.interp(np.linspace(0,s[-1],n),s,x) for x in p.T],1)
def outline(path):
    tokens=re.findall(r'[MLCQZ]|-?\d+(?:\.\d+)?',path)
    assert tokens[0]=='M'
    p=[float(a) for a in tokens[1:3]];i=3;arcs=[]
    while tokens[i]!='Z':
        if tokens[i] in 'CLQ':
            op=tokens[i];i+=1
        n={'L':2,'C':6,'Q':4}[op]
        pts=A(tokens[i:i+n],float).reshape(-1,2)
        arcs.append(bez([p,*pts]));p=pts[-1];i+=n
    if not np.allclose(p,arcs[0][0]):arcs.append(bez([p,arcs[0][0]]))
    return arcs
def center(path):
    arcs=outline(path)
    # Main tip = lowest authored path endpoint; match boundary arc lengths.
    tip=1+int(np.argmax([a[-1,1] for a in arcs[:-1]]))
    u=resample(np.vstack(arcs[:tip]),201);v=resample(np.vstack(arcs[tip:])[::-1],201)
    mid=(u+v)*.5
    if path.startswith('M227 28'):
        # Flyaway folds back on itself. Trace the main arc instead of the return loop.
        mid=np.vstack([bez([[227,28],[166,8],[121,93],[104,147]]),bez([[104,147],[86,194],[43,242],[89,270]])])
    return resample(mid,9),np.linalg.norm(u-v,axis=1).max()
def collect(k):
    groups={}
    def walk(g,mat):
        for op,args in re.findall(r'(translate|scale)\(([^)]+)\)',g.get('transform','')):
            a=list(map(float,args.split()))
            if op=='scale':mat=mat@np.diag([*a,1])
            else:mat=mat@A([[1,0,a[0]],[0,1,a[1] if len(a)>1 else 0],[0,0,1]])
        if g.get('data-lock'):
            key=g.get('data-lock');d=g[1].get('d')
            xy,w=center(d)
            xy=np.c_[xy,np.ones(9)]@mat.T
            groups.setdefault(key,[]).append((xy[:,:2],w,d))
        else:
            for c in g:walk(c,mat)
    walk(ET.parse(art/'locks/all'/f'{k}.svg').getroot(),np.eye(3))
    return groups
def measure():
    obs={key:{} for key in pal}
    cameras={};sources={};aux=[]
    for k in dirs:
        imgs={}
        for folder in ['bangs','short','long','back','all']:
            path=art/'art'/folder/(k+'.png')
            sources[str(path.relative_to(art))]=hashlib.sha256(path.read_bytes()).hexdigest()
            imgs[folder]=A(Image.open(path).convert('RGB'),dtype=np.int16)[:310]
        # Head axis from the unrigged reference image, not a skeleton.
        mask=A(Image.open(art.parent/'koyomi-base-art-v1/art'/(k+'.png')).convert('RGB'))[:310].min(2)<155
        top=int(np.nonzero(mask)[0].min())
        spans=[np.flatnonzero(mask[j]) for j in range(top+89,top+107)]
        cx=float(np.median([(s[0]+s[-1])/2 for s in spans]))
        cameras[k]=dict(cx=cx,top=top,yaw=int(k))
        for key,group in collect(k).items():
            # Underpaint precedes strands. Ignore the final fine contour in rear quarter views.
            idx=-2 if k in ['135','225'] and len(group)>1 and group[-1][2].startswith('M171 44') else -1
            xy,w,d=group[idx]
            for rank,(pts,_,path) in enumerate(group):
                if path!=d:aux.append(dict(angle=k,id=key,order=rank,line=pts.round(3).tolist()))
            folder=dict(F='bangs',S='short',L='long',B='back')[key[0]]
            rgb=A(list(bytes.fromhex(pal[key][1:])))
            def support(img):
                return [bool((np.max(abs(img[y-7:y+8,x-7:x+8]-rgb),axis=2)<=5).any()) for x,y in np.rint(xy).astype(int)]
            obs[key][k]=dict(line=xy.round(3).tolist(),solo=support(imgs[folder]),full=support(imgs['all']))
    save('observations.json',dict(cameras=cameras,curves=obs,auxiliary=aux,sources=sources))
    print(cameras,len(aux),sum(map(len,obs.values())))
    return obs,cameras
if __name__=='__main__':measure()
