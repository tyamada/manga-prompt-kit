from motion import *
def dress(p,r):
    m=garment(p,r)
    inv=r['Pelvis'].transpose(0,2,1)
    shirt=m['shirt'];belt=m['belt']
    # lift in pelvis space with a smooth distance falloff along the hem
    hem=shirt[:,-1]@r['Pelvis']
    lift=np.zeros(hem.shape[:2])
    for side in sides:
        pants=m['pants'+side][:,:6].reshape(len(hem),-1,3)@r['Pelvis']
        d=pants[:,None]-hem[:,:,None]
        height=d[:,:,:,1]+6-.002*(d[:,:,:,0]**2+d[:,:,:,2]**2)
        z=height.max(2)
        # C1 onset of lift without a hard contact kink
        lift=np.maximum(lift,np.where(abs(z)<6,(z+6)**2/24,np.maximum(z,0)))
        # Open the underarm gradually towards the sleeve edge.
        sign=-1 if side=='.R' else 1
        m['sleeve'+side]+=r['Thorax'][:,None,None,:,0]*sign*V([0,0,0,1,5,12,12,10])[None,:,None,None]
    for i in range(2):
        lift=np.maximum(lift,(np.roll(lift,-1,1)+np.roll(lift,1,1))*.5)
    delta=lift[:,:,None]*r['Pelvis'][:,None,:,1]
    shirt[:,7:]+=np.linspace(0,1,13)[None,:,None,None]*delta[:,None]
    belt+=np.linspace(1,.60,6)[None,:,None,None]*delta[:,None]
    return m
def scan(x,correct):
    pose=unpack(x)
    p,r=fk(pose)
    b,g=body(p,r)
    mesh=dress(p,r) if correct else garment(p,r)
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
    c=crossings(mesh)
    metrics['cross']=c.sum((1,2))
    for i,a in enumerate(panels):
        for j in range(i,len(panels)):
            if c[:,i,j].any():issues[a+'/'+panels[j]]=c[:,i,j]>0
    return metrics,{k:v for k,v in issues.items() if v.any()}
