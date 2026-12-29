from hem import *
from apply_sequence import export

def cross(x):
    # Keep the timing of the bilateral elbow drive and give the two arms
    # distinct lanes. Reach forward before moving toward the midline.
    e=unpack(x)
    drive=(e['Elbow.R'][:,0]+e['Elbow.L'][:,0])/2
    t=smooth(drive[:,None],8)[:,0]
    t=np.maximum(0,t-t[[0,-1]].max())
    t/=t.max()
    t=t+.44*t*(1-t)
    result=x.copy()
    a=unpack(result)
    for side,goal in zip(sides,[[20.51,2.04,-12.81,54.19,51.04,84.94,27.13,-20.73,5.77],
                               [19.79,1.44,-.52,47.67,67.46,118.54,30.19,-33.61,2.26]]):
        angles=t[:,None]*V(goal)
        angles[:,2]*=t**2
        angles[:,3]*=1+.6*(1-t)
        for joint,values in zip(['Clavicle','Shoulder','Elbow','Wrist'],np.split(angles,[2,5,7],axis=1)):
            a[joint+side][:]=values
    return result

def build():
    model=json.loads((v5/'skeleton.json').read_text())
    model.update(version=6,clothing='build.py:sample',constraint='build.py:cross + hem.py:stabilize')
    (root6/'motions').mkdir(exist_ok=True)
    for k,path in model['motions'].items():
        d=read(k)
        y=cross(d['input']) if k=='crossArms' else d['v5']
        motion=export(y,d['translation'])
        if k in ['sit','crouch']:
            p,r=fk(unpack(y))
            m=stabilize(dress(p,r),p,r,9,1)
            motion['panels']=k+'.npz'
            np.savez_compressed(root6/'motions'/motion['panels'],shirt=m['shirt'],belt=m['belt'])
        (root6/path).write_text(json.dumps(motion)+'\n')
    (root6/'skeleton.json').write_text(json.dumps(model,ensure_ascii=False,indent=2)+'\n')

def sample(name,frames):
    # Positions and garment coordinates are root-relative. Apply d exactly once.
    m=json.loads((root6/'motions'/(name+'.json')).read_text())
    f=np.asarray(frames,dtype=float)
    if f.ndim!=1 or not np.isfinite(f).all() or f.min()<0 or f.max()>m['count']-1:raise ValueError('frame range')
    i=f.astype(int);j=np.minimum(i+1,m['count']-1)
    def blend(a):
        a=V(a)
        return a[i]+(a[j]-a[i])*(f-i).reshape((-1,)+(1,)*(a.ndim-1))
    y=pack({k:blend(a) for k,a in m['degrees'].items()})
    p,r=fk(unpack(y))
    mesh=dress(p,r)
    if 'panels' in m:
        with np.load(root6/'motions'/m['panels']) as panels6:
            for k in panels6.files:mesh[k]=blend(panels6[k])
    return y,p,r,mesh,blend(m['translation'])
if __name__=='__main__':build()
