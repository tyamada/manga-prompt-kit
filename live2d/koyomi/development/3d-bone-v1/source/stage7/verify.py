import sys,json,math,csv
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import check_core as core
import numpy as np
root=Path(sys.argv[2])
def read(p):return json.loads(p.read_text())
m=core.Model(root)
cfg=read(next(root.glob('*.vtube.json')))
base=m.update({})
ref=read(root/cfg['FileReferences']['Model'])['FileReferences']
assert set(p['OutputLive2D'] for p in cfg['ParameterSettings'])<=set(m.pids)
for e in ref['Expressions']:
    assert set(p['Id'] for p in read(root/e['File'])['Parameters'])<=set(m.pids)
rows=[]
for key,items in ref['Motions'].items():
    doc=read(root/items[0]['File'])
    d=doc['Meta']['Duration']
    funcs={z['Id']:core.curve(z['Segments']) for z in doc['Curves']}
    assert set(funcs)<=set(m.pids)
    times=[round(i/60,7) for i in range(math.ceil(d*60-1e-6))]+[d]
    peak=0
    for t in times:
        g=m.update({k:f(t) for k,f in funcs.items()})
        assert np.isfinite(np.vstack(list(g.values()))).all()
        diff=max(float(np.max(np.abs(g[n]-base[n]))*512) for i,n in enumerate(m.names) if m.opac[i]>.001)
        peak=max(diff,peak)
    assert peak>0 and diff<.001,(key,peak,diff)
    rows.append([key,d,len(times),round(peak,4),diff])
with open('core.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['motion','seconds','samples','max_vertex_shift_px','end_shift_px']);w.writerows(rows)
print(len(rows),sum(r[2] for r in rows),len(m.names))
