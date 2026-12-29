from mix import *
import optimize as opt
# Compare staggered transition centres on a reduced projection, retaining
# identical key geometry and completely opaque anchors between sectors.
for s in range(3):
    scores=[]
    for variant in range(10):
        opt.build(s,variant)
        dist=[]
        for i,st in enumerate(series(D,s)):
            if i%2 or i==1440:continue
            if i==0:
                lut=np.full((256,256,256),4,'u1')
                for j,t in enumerate([24,8]):
                    for r,g,b in np.vstack([st[2][:,:3],[245,246,252]]).astype(int):
                        lut[max(0,r-t):r+t+1,max(0,g-t):g+t+1,max(0,b-t):b+t+1]=1-j
            x=lut[tuple(raster(*st,w=144).transpose(2,0,1))]
            dist.append([np.count_nonzero(x),np.count_nonzero(x==4)])
        m=np.array(dist).reshape(24,30,2)
        ref=np.loadtxt(f'mix25-{s}.csv',delimiter=',',skiprows=1)
        base=np.roll(ref[:,1:3],1,0)[::2].reshape(m.shape)*(144/256)**2
        extra=np.maximum(0,m-base)
        scores.append((m.mean(1)+.45*m.max(1))@[1,3]+extra.max(1)@[1.45,2.1])
    best=np.argmin(scores,0)
    print(s,best,flush=True)
    np.savetxt(Path('.')/f'choice{s}.txt',best,fmt='%d')
    opt.build(s,np.r_[best,best[0]][np.arange(721)//30])
