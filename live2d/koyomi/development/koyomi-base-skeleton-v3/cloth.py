from engine import *
# Rings in local garment space. Sleeve, jersey, waistband and leg panels overlap at seams.
M=20
theta=np.arange(M)*2*np.pi/M
def ring(w,d):return np.stack([w*np.cos(theta),np.zeros(M),d*np.sin(theta)],axis=1)
def polar(mat):
    u,s,v=np.linalg.svd(mat)
    return u@v
def garment(p,r,correct):
    pieces={}
    def make(name,sections):
        rings=[]
        for center,mat,w,d in sections:
            rings.append(center[:,None,:]+ring(w,d)@np.swapaxes(polar(mat) if correct else mat,1,2))
        pieces[name]=np.stack(rings,axis=1)
    top=[]
    for a,b,width,depth in [('Neck','Thorax',36,36),('Thorax','Chest',107,63),('Chest','Spine',92,77),('Spine','Waist',83,67),('Waist','Pelvis',113,80)]:
        w2,d2={'Thorax':(107,63),'Chest':(92,77),'Spine':(83,67),'Waist':(113,80),'Pelvis':(128,89)}[b]
        for u in np.arange(4)/4:
            def orientation(k):
                par=N[k]['parent'] or k
                return (r[par]+r[k])/2
            mat=(1-u)*orientation(a)+u*orientation(b)
            top.append((p[a]*(1-u)+p[b]*u,mat,width*(1-u)+w2*u,depth*(1-u)+d2*u))
    make('shirt',top)
    make('belt',[(p['Pelvis']+r['Pelvis']@V([0,h,0]),r['Pelvis'],w,d) for h,w,d in [(63,113,82),(42,119,86),(18,127,90),(0,130,91),(-32,133,91),(-57,116,81)]])
    for side in ['.R','.L']:
        sh,el,hip,knee,ank=[k+side for k in ['Shoulder','Elbow','Hip','Knee','Ankle']]
        upper=r[sh];chest=r['Clavicle'+side]
        sleeve=[]
        for u,w in [(-.135,13),(-.08,28),(0,35),(.1,37),(.23,36),(.37,34),(.5,33),(.62,34)]:
            q=np.clip((u+.13)/.45,0,1)
            mat=upper if correct else chest*(1-q)+upper*q
            sleeve.append((p[sh]+u*(p[el]-p[sh]),mat,w,w))
        make('sleeve'+side,sleeve)
        leg=[]
        for u in np.linspace(0,2,33):
            v=u if u<=1 else u-1
            a,b=(hip,knee) if u<=1 else (knee,ank)
            c=p[a]*(1-v)+p[b]*v
            ys=[0,.2,.55,.9,1,1.28,1.6,1.92,2]
            w=np.interp(u,ys,[66,66,53,43,41,44,39,26,25])
            d=np.interp(u,ys,[76,77,60,49,46,47,39,31,30])
            q=np.clip((u-.79)/.42,0,1)
            mat=r[hip]*(1-q)+r[knee]*q
            if not correct and u<.35:
                mat=r['Pelvis']*(1-u/.35)+r[hip]*u/.35
            if correct:
                # Rotate each cross section around a fixed point on the leg.
                q=np.clip((u-.60)/.8,0,1)
                mat=r[hip]*(1-q)+r[knee]*q
            leg.append((c,mat,w,d))
        make('pants'+side,leg)
    if correct:
        # Lift the shirt hem above the rising thigh volumes; blend up the torso.
        m=pieces['shirt'];hem=m[:,-1]
        lift=np.zeros(hem.shape[:2])
        b=volume(p,r)
        for side in ['.R','.L']:
            for center,radius in b['Thigh'+side]:
                d=hem-center[:,None,:]
                h=np.sqrt(np.maximum(0,(radius+3)**2-d[:,:,0]**2-d[:,:,2]**2))
                lift=np.maximum(lift,np.where(h>0,h-d[:,:,1],0))
        # Bound the difference between neighbouring columns. Never lower a cleared column.
        for i in range(M//2):
            lift=np.maximum(lift,np.maximum(np.roll(lift,1,1),np.roll(lift,-1,1))-14)
        lift=np.maximum(lift,(lift+np.roll(lift,1,1)+np.roll(lift,-1,1)+2*np.maximum(lift,np.maximum(np.roll(lift,1,1),np.roll(lift,-1,1))))/5)
        w=np.clip((m[:,10:11,:,1]-m[:,:,:,1])/(m[:,10:11,:,1]-hem[:,None,:,1]),0,1)
        m[:,:,:,1]+=w*lift[:,None,:]
        # A continuous waistband shares the lowest ring with the shirt.
        belt=pieces['belt']
        belt[:,0]=m[:,-1]
        belt[:,-1,:,1]+=.32*lift
        for j in [1,2,3,4]:
            belt[:,j]=m[:,-1]*(1-j/5)+belt[:,-1]*j/5+(belt[:,j]-belt[:,j].mean(1,keepdims=True))*([0,.03,.07,.085,.08][j])
    return pieces
def edges(mesh):
    v=mesh[:,1:]-mesh[:,:-1]
    u=np.roll(mesh,-1,axis=2)-mesh
    return v,u
def audit(mesh,ref):
    v,u=edges(mesh);v0,u0=edges(ref)
    ds=norm(v)/norm(v0);dt=norm(u)/norm(u0)
    # Orient both triangles against the local outward radius.
    rad=mesh-mesh.mean(2,keepdims=True)
    t1=np.cross(u[:,:-1],v);t2=np.cross(u[:,1:],np.roll(v,-1,axis=2))
    flip=((t1*rad[:,:-1]).sum(-1)<=0)|((t2*np.roll(rad[:,1:],-1,axis=2)).sum(-1)<=0)
    return np.stack([np.minimum(ds.min((1,2)),dt.min((1,2))),np.maximum(ds.max((1,2)),dt.max((1,2))),flip.sum((1,2))],axis=-1)
