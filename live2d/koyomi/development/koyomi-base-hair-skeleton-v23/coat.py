from dress import *
def contact(r,m,g):
    x=transform(m,r[:,9:])
    tri=np.ascontiguousarray(np.stack([sheet(z) for z in x.reshape(-1,33,3,3)]))
    ids=np.full(len(tri),-1,np.int32)
    coat=np.ascontiguousarray(body(g*48))
    lib.scan(ptr(tri),len(tri),128,ptr(coat),len(coat),ptr(ids))
    return (ids.reshape(-1,12)>=0)
def angle_at(g,table):
    f=np.clip(g*20,0,20)
    k=f.astype(int).clip(0,19)
    i=np.arange(len(g))
    return table[k,i]+(f-k)[:,None]*(table[k+1,i]-table[k,i])
def build(q,h):
    # Sample from the safe outer angle inward. Keep a margin for shoulder travel.
    step=6
    a=q[::step];b=h[::step]
    tab=np.zeros((21,len(a),12))
    for k in range(1,21):
        z=k/20
        g=np.full(len(a),z)
        m=rot(yaw[::step],g*pitch[::step])
        for u in np.arange(0,1.21,.08):
            _,r=posed(a,b,g,m,np.full((len(g),12),u))
            mask=contact(r,m,z)
            if not mask.any():break
            tab[k][mask]=u+.16
    # Majorise contacts across nearby angle/lift combinations before smoothing.
    for axis,n in [(1,6),(0,2)]:
        y=np.arange(tab.shape[axis])
        sample=lambda x,d:x.take(y+d,axis,mode='wrap' if axis else 'clip')
        high=np.maximum.reduce([sample(tab,d) for d in range(-n,n+1)])
        tab=sum(sample(high,d) for d in range(-n//2,n//2+1))/(n//2+n//2+1)
    tab[1:6,:,0:4]=np.maximum(tab[1:6,:,0:4],np.array([.53,.57,.61,.69,.69])[:,None,None]*[1,0,1,0])
    tab[0]=0
    grid=np.arange(N)/step
    t=grid.astype(int)
    return tab[:,t]+(grid-t)[None,:,None]*(tab[:,(t+1)%len(a)]-tab[:,t])
if __name__=='__main__':
    q,L,h,p=fresh()
    tab=build(q,h)
    np.save('cloth.npy',tab)
def smooth(v,sigma):
    f=np.fft.rfftfreq(len(v))
    return np.fft.irfft(np.fft.rfft(v,axis=0)*np.exp(-.5*(f*2*np.pi*sigma)**2)[:,None],axis=0)
def angles20(g,table):
    a=angle_at(g,table)
    # Spread shoulder contact over the cyclic motion before rotating the links.
    return smooth(a,34)
