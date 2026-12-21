"""Compare all visible vertices and layer order outside the five affected parts."""
import sys,json,math,csv
from pathlib import Path
import numpy as np
sys.path.insert(0,sys.argv[1])
import check_core as core
old,new=[Path(s)/'expanded'/'koyomi-bone-v1-integrated' for s in sys.argv[2:4]]
a,b=core.Model(old),core.Model(new)
assert a.names==b.names
changed=['PointArm'+n for n in ['ElbowUnderR','UpperSleeveR','ForeSleeveR','CuffR','HandR']]
idx=[a.names.index(n) for n in changed]
def stack(m):
    return [i for i in np.argsort(m.orders[:len(m.names)]) if m.opac[i]>.001 and i not in idx]
with open('regression.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['motion','samples','affected_samples','other_vertex_max_difference_px'])
    for path in sorted(new.glob('*.motion3.json')):
        d=json.loads(path.read_text())
        c={z['Id']:core.curve(z['Segments']) for z in d['Curves']}
        dur=d['Meta']['Duration']
        ts=[i/60 for i in range(math.ceil(dur*60-1e-6))]+[dur]
        peak=0;hits=0
        for t in ts:
            p={k:v(t) for k,v in c.items()}
            g,h=a.update(p),b.update(p)
            assert a.opac[:len(a.names)]==b.opac[:len(a.names)]
            order=stack(a)
            assert order==stack(b)
            if any(a.opac[j]>.001 for j in idx):hits+=1
            for j in order+idx[1:]:
                n=a.names[j]
                peak=max(peak,float(np.max(abs(g[n]-h[n])))*512)
        assert peak<.001
        print(path.name,len(ts),hits,peak)
        w.writerow([path.name,len(ts),hits,peak])
