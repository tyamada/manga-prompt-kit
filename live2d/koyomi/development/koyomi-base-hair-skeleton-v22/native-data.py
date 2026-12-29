from model import *
import sys,struct
from PIL import ImageColor
colors=np.array([ImageColor.getrgb(palette[n]) for n in names]+[(227,231,241),(202,213,228),(115,68,134)],np.uint8)
with open(sys.argv[1],'wb') as f:
    f.write(colors.tobytes())
    cap=cap_mask()
    for stage,g in enumerate([np.zeros(N),((1-np.cos(4*np.pi*np.arange(N)/N))/2)**1.4,np.ones(N)]):
        q,L,h,p,m=model(g)
        for i in [*range(0,1440,180),260]:
            a=m[i]
            bg=[skin[~cap]@a.T,skin[cap]@a.T,body(48*g[i])]
            surfaces,_=bundles(h[i],i,a,p)
            ends=np.zeros(22,np.int32);fill=np.empty((80000,3,3))
            assert lib.coverage(ptr(fill),len(fill),ptr(ends))>=0
            groups=bg+[s@a.T for s in surfaces]+[fill[x:y]@a.T for x,y in zip(ends,ends[1:])]
            tags=np.repeat(np.array([21,23,22,*range(21),*range(21)],np.int32),list(map(len,groups)))
            pos=np.concatenate(groups)*[2.98,-2.98,2.98]+[896,668,0]
            f.write(struct.pack('4i',stage,i,len(tags),sum(map(len,groups[:24]))))
            f.write(tags.tobytes());f.write(pos.tobytes())

            raw=[[sheet(v)] for v in h[i]]
            for j,b in p[i]:raw[j].append(sheet(b))
            for j,b in enumerate(sockets(h[i],m[i])):raw[j].append(sheet(b))
            items=bg+[np.concatenate(v)@a.T for v in raw]
            ids=np.repeat(np.array([21,23,22,*range(21)],np.int32),list(map(len,items)))
            xyz=np.concatenate(items)*[2.98,-2.98,2.98]+[896,668,0]
            f.write(struct.pack('i',len(ids)));f.write(ids.tobytes());f.write(xyz.tobytes())
