"""Measure visible right-hand mesh motion at actual playback rates."""
import numpy as np

def travel(m,c,end):
    points=[]
    for t in np.arange(0,end,1/120):
        g=m.update({k:f(t) for k,f in c.items()})
        hands=[n for j,n in enumerate(m.names) if n.startswith(('HandR','WaveReturnArt')) and m.opac[j]>.99]
        assert len(hands)==1
        points.append(g[hands[0]].mean(0)*[512,-512])
    result={}
    for k in (1,2):
        dx=np.diff(points[::k],axis=0)
        dist=np.linalg.norm(dx,axis=1)
        result[str(120//k)]=dict(maxPx=round(float(dist.max()),3),totalPx=round(float(dist.sum()),3))
    return result
