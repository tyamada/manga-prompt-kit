from panels import *
def overlaps(first,second):
    a=forbidden(first,second)
    return bool(((a[:,0]<=1e-7)&(a[:,1]>=-1e-7)).any())
def sample():
    q,l,h=scene();data=np.load('response.npz')
    h[:,18]+=data['back'][:,:,None]
    apply(h,data['offsets'],data['local'])
    t=data['lift']
    panel=data['patches']
    counts=[['path','samples','F1_LR1','LR1_clothing','LR1_head','any_clothing','max_length_error','max_step','max_second']]
    details=[['path','frame','yaw','lift_fraction','F1_LR1','LR1_clothing','LR1_head','clothing_locks']]
    cover=next(sheet(p) for (k,j,_),p in zip(extras,panel) if k==5 and j==18)
    for j in range(25):
        moving=j>20
        u=np.arange(N)/N
        g=np.full(N,j/20)
        if moving:
            g=(1-np.cos((2 if j<23 else 4)*np.pi*u+((j-21)%2)*np.pi))/2
            if j>=23:g=g**1.4
        label=['rise','fall','twice_up','twice_down'][j-21] if moving else '%03d'%(5*j)
        weight=np.exp(-(np.minimum(np.arange(N),N-np.arange(N))/185)**4)
        amount=1-(1-g)**3*(1-weight)-weight*(1-g)**6.5
        points,w=swing(q[:,9],h[:,9],t*amount)
        angles=rot(yaw,g*pitch)
        coat0=body(0);dc=body(48)-coat0
        results=[]
        for i in range(N):
            lr=sheet(w[i])
            face=overlaps(sheet(h[i,0]),lr)
            coat=(coat0+g[i]*dc)@angles[i]
            hit=overlaps(lr,coat) if (w[i]@angles[i,1]).min()<=-117 else False
            head=overlaps(lr,V[F]) if moving else False
            if i==900:assert not overlaps(cover,lr)
            ids=[]
            if moving:
                for n,row in enumerate(h[i]):
                    if n==9:
                        if hit:ids.append(names[n])
                    elif (row@angles[i,1]).min()<=-117 and overlaps(sheet(row),coat):ids.append(names[n])
                if i%180==0:
                    for (k,n,_),patch in zip(extras,panel):
                        if k*180==i and names[n] not in ids and overlaps(sheet(patch),coat):ids.append(names[n])
            if moving or hit or face:details.append([label,i,i/4,g[i],int(face),int(hit),int(head) if moving else '',','.join(ids)])
            results.append([face,hit,head,bool(ids)])
        err=abs(norm(np.diff(points,axis=1))-l[9]).max()
        v=points[::2]
        scores=[norm(np.diff(np.concatenate([v,v[:k]]),k,axis=0)).max() for k in (1,2)]
        vals=np.sum(results,axis=0).tolist()
        if not moving:vals[2:]=['','']
        counts.append([label,N,*vals,err,*scores])
        print(label,vals,scores,flush=True)
    write('sweep.csv',counts);write('ramp.csv',details)
    assert all(a[2]==a[3]==0 and a[6]<1e-6 and a[7]<2.625 and a[8]<.08193 for a in counts[1:])
if __name__=='__main__':sample()
