from model import *
from PIL import ImageColor
D=Path('scratch')
D.mkdir(exist_ok=True)
for mode,g in enumerate([np.zeros(N),((1-np.cos(4*np.pi*np.arange(N)/N))/2)**1.4,np.ones(N)]):
    q,L,h,p,m=model(g)
    print(mode,flush=True)
    np.savez(D/f'pose{mode}',q=q,L=L,m=m,h=h)
    meshes={}
    def add(id,c,b,depth=None):
        # Store draw order and projected pixels, with depth increasing toward camera.
        z=b[...,2].mean((1,2)) if depth is None else depth
        xy=b[...,:2]*[2,-2]+[512,394]
        meshes[id]=(c,np.column_stack([np.rint(500+2*z).clip(1,999),xy.reshape(len(b),-1)]).astype('>f4'))
    x=transform(m,h)
    s=transform(m,np.array([sockets(a,b) for a,b in zip(h,m)]))
    for j,n in enumerate(names):
        for k in range(2):
            add(n+'Band'+str(k),palette[n],x[:,j,k*16:k*16+17])
        add(n+'Root',palette[n],s[:,j])
    cursor=np.zeros(N,int)
    for t,(k,j,_) in enumerate(extras):
        a=np.repeat(h[:,j,np.r_[0,0:33],1:2],3,2)
        for i in np.where(abs((np.arange(N)-k*180+720)%1440-720)<180)[0]:
            n,b=p[i][cursor[i]]
            assert n==j
            cursor[i]+=1
            a[i]=b
        add(names[j]+'Fan'+str(t),palette[names[j]],transform(m,a))
    assert all(len(r)==c for r,c in zip(p,cursor))
    rings=V[1:-1].reshape(60,48,3)
    for j in range(24):
        r=rings[:,(2*j+np.arange(3))%48]
        for k,section in enumerate([np.vstack([np.tile(V[0],(1,3,1)),r[[0,2,5,8]]]),np.vstack([r[8::5],r[-1:],np.tile(V[-1],(1,3,1))])]):
            v=section.mean((0,1))
            add(f'Scalp{j}Zone{k}','#734486' if k==0 or v[2]<abs(v[0]) else '#e3e7f1',section@m[:,None].transpose(0,1,3,2))
    for j in range(3):
        t=np.linspace(0,np.pi,21)
        if j<2:
            a=np.array([[-1,0,1]]).T
            y=42*np.sin(t)*a
            b=np.stack([np.broadcast_to((2*j-1)*(101+65*np.cos(t)),y.shape),y-207,y*0],-1).transpose(1,0,2)
        else:b=np.array([[[c*(36+9*a),-147-13*a,0] for c in (-1,0,1)] for a in t])
        add(f'Coat{j}','#cad5e4',b+g[:,None,None,None]*[0,48 if j<2 else 14.88,0])
    from layer import arrange
    (D/'base').mkdir(exist_ok=True)
    with open(D/'base'/f'mesh{mode}.bin','wb') as base:
        for c,v in meshes.values():v[np.arange(721)*2%N].tofile(base)
    (D/'base'/'spec.tsv').write_text(''.join(f'{id}\t{c}\t{(v.shape[1]-1)//6}\n' for id,(c,v) in meshes.items()))
    arrange(meshes)
    (D/"old").mkdir(exist_ok=True)
    with open(D/"old"/f'mesh{mode}.bin','wb') as f:
        for c,v in meshes.values():v[np.arange(721)*2%N].tofile(f)
    (D/'old'/'spec.tsv').write_text(''.join(f'{id}\t{c}\t{(v.shape[1]-1)//6}\n' for id,(c,v) in meshes.items()))
