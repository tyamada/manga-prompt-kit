from paths import *
def refine(h,patches,back):
    # Fit the view-specific cover using exact face overlap instead of neighboring vertex heights.
    f=900;m=view[f]
    idx=next(i for i,(k,n,e) in enumerate(extras) if n==18 and k==5)
    raw=extra_mesh(h[f,18]-back[f,:,None],225,extras[idx][2])
    others=np.concatenate([sheet(row@m.T) for row in h[f]]+[V[F]@m.T])
    upper=np.array([span(row,others)[1] for row in sheet(raw@m.T).reshape(32,4,3,3)])
    required=np.maximum(np.r_[upper,0],np.r_[0,upper])+1.25
    fitted=spread(required,.75,0,False)
    patches[idx]=raw+fitted[:,None,None]*m[2]
    write('cover225.csv',[['row','original_depth','minimum_shift_front','shift','final_depth']]+
          [[i,c@m[2],required[i],fitted[i],c@m[2]+fitted[i]] for i,c in enumerate(raw[:,1])])
    print('depth',upper.max(),fitted.max())
    for b,(key,n,e) in enumerate(extras):
        if n not in (16,17):continue
        f=key*180;m=view[f]
        obstacles=[sheet(h[f,18]@m.T)]+[sheet(p@m.T) for p,(k,j,_) in zip(patches,extras) if k==key and j==18]
        if key==7 and n==16:
            obstacles.extend([sheet(h[f,a]@m.T) for a in (19,20)])
            # Taper the layer displacement before the collar so the ends stay put.
            u=np.clip((np.arange(33)-10)/12,0,1)
            patches[b]+=60*(1-u*u*(3-2*u))[:,None,None]*m[2]
        spans=forbidden(sheet(patches[b]@m.T),np.concatenate(obstacles))
        for step in range(301):
            val=((step+1)//2)*(-1 if step%2 else 1)
            if np.any((spans[:,0]-1<=val)&(val<=spans[:,1]+1)):continue
            candidate=patches[b]+val*m[2]
            if len(forbidden(sheet(candidate@m.T),body(0))) and np.any(np.prod(forbidden(sheet(candidate@m.T),body(0)),1)<=0):continue
            if key==7 and n==16 and np.any(np.prod(forbidden(sheet(candidate@raised[f].T),body(48)),1)<=0):continue
            patches[b]=candidate;print('extra',key,n,val);break
        else:raise ValueError('panel clearance')
def build():
    q,l,h=scene()
    b,patch,p,v,t=correct(q,h)
    delta,local=detailed(h)
    apply(h,delta,local)
    refine(h,patch,b)
    np.savez_compressed('response.npz',back=b,patches=patch,lift=t,offsets=delta,local=local)
if __name__=='__main__':build()
