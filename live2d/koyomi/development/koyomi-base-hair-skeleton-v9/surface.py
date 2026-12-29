from solve import *
from PIL import Image
def head_mesh():
    # Intersect silhouette strips at each height, keeping front/back asymmetry.
    strips=[]
    for name,c in sorted(measure['cameras'].items()):
        gray=np.array(Image.open(home.parent/'koyomi-base-art-v1/art'/(name+'.png')).convert('RGB')).min(2)
        span=[]
        for dy in range(4,241,4):
            x=np.where(gray[c['top']+dy]<230)[0]-c['cx']
            span.append([-x.min(),x.max()])
        strips.append(span)
    limit=np.array(strips).transpose(1,0,2).reshape(-1,16)
    normals=(R[:,None,0]*np.array([-1,1])[None,:,None]).reshape(-1,3)
    angle=np.arange(48)*np.pi/24
    ray=np.stack([np.cos(angle),angle*0,-np.sin(angle)],1)
    radius=(limit[:,None,:]/np.maximum(ray@normals.T,1e-9)).min(2)
    rings=radius[:,:,None]*ray
    rings[:,:,1]=115-np.arange(4,241,4)[:,None]
    verts=np.vstack([[0,115,0],rings.reshape(-1,3),[0,-126,0]])
    faces=[]
    for i in range(48):
        a=1+i;b=1+(i+1)%48
        faces.append([0,b,a])
        for k in range(59):
            faces.extend([[a,b,b+48],[a,b+48,a+48]])
            a+=48;b+=48
        faces.append([a,b,len(verts)-1])
    return verts,np.array(faces)[:,::-1].copy()
V,F=head_mesh()
a,b=np.meshgrid(np.arange(8)*np.pi/4,np.linspace(-np.pi/2,np.pi/2,15))
A=np.stack([np.cos(a)*np.cos(b),np.sin(b),-np.sin(a)*np.cos(b)],-1).reshape(-1,3)
limit=(V@A.T).max(0)
def gap(q):
    return (q@A.T-limit).max(-1)
def clear(q):
    for j in range(21):
        t=np.where(visible[:,j])[0]*90
        f=np.arange(720)
        # Project a smooth circular correction onto the nullspace of visible camera constraints.
        basis=R[t//90,:2]
        K=np.exp(-2*(np.sin(np.pi*(f[:,None]-t)/720)*720/(2*np.pi*39))**2)
        H=np.linalg.inv((K[t][:,None,:,None]*np.einsum('abc,dec->abde',basis,basis)).reshape(len(t)*2,-1))
        span=np.arange(-150,151,2)
        key=q[t,j];rays=R[t//90,2]
        samples=np.concatenate([key,(key[:,1:]+key[:,:-1])*.5],1)
        depth=gap(samples[:,None]+span[None,:,None,None]*rays[:,None,None]).min(-1)
        shifts=span[np.argmin(np.abs(span)+1000*(depth<4),axis=1)]
        q[:,j]+=periodic(t,shifts[:,None]*rays)[:,None]
        for _ in range(30):
            v=q[:,j]
            s=np.concatenate([v,(v[:,1:]+v[:,:-1])*.5],1)
            g=gap(s)
            i,b=np.unravel_index(g.argmin(),g.shape)
            if g[i,b]>=.6:break
            d=normalized(s[i,b]*[1,.8,1])
            w=np.exp(-2*(np.sin(np.pi*(f-i)/720)*720/(2*np.pi*39))**2)
            base=w[:,None]*d
            coef=H@np.einsum('abc,ac->ab',basis,base[t]).ravel()
            delta=base-K@np.einsum('abc,ab->ac',basis,coef.reshape(-1,2))
            v+=delta[:,None]*min(45,(1.6-g[i,b])/max(.08,delta[i]@d))
        print(names[j],round(float(g.min()),3),i,end=' / ')
    print()
if __name__=='__main__':
    d=np.load('rotation.npz');q=d['q']
    clear(q);stats(q)
    print('B1 span',norm(q[:,13,0]-V[0]).max())
    np.savez_compressed('clear.npz',q=q,L=d['L'])
