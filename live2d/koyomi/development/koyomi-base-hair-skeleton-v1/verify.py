from measure import *
def read(file):return json.loads((root/file).read_text())
m=read('hair.json')
o=read('observations.json')
g=read('hair.gltf')
nodes=m['nodes'];assert len(nodes)==190 and len(m['chains'])==21
from build import camera,origin,clearance
import base64
binary=base64.b64decode(g['buffers'][0]['uri'].split(',')[1])
vertices=np.frombuffer(binary,dtype='<f4').reshape(-1,3)[:336]
for i,(name,n) in enumerate(nodes.items()):
    q=g['nodes'][i];assert q['name']==name and q['translation']==n['local']
    if n['parent']:
        assert i in g['nodes'][list(nodes).index(n['parent'])]['children']
        assert np.max(abs(A(n['local'])+nodes[n['parent']]['xyz']-n['xyz']))<1e-5
errors=[];adjusted=[];supported=[];preview=[]
for k,chain in m['chains'].items():
    xyz=A([nodes[n]['xyz'] for n in chain])
    assert xyz.shape==(9,3) and clearance(xyz)>1.011
    preview.extend(np.stack([xyz[:-1],xyz[1:]],1).reshape(-1,3))
    assert np.min(np.linalg.norm(np.diff(xyz,axis=0),axis=1))>1
    for a,s in o['curves'][k].items():
        raw=xyz@camera(a).T+origin(m['cameras'][a]);delta=raw-s['line']
        errors.extend(np.linalg.norm(delta,axis=1))
        adjusted.extend(np.linalg.norm(delta+m['screenOffsets'][k][a],axis=1))
        supported.extend(np.linalg.norm(delta,axis=1)[s['full']])
assert len(errors)==1179 and max(adjusted)<.0001
np.testing.assert_allclose(preview,vertices,atol=.00002)
for file,sha in o['sources'].items():assert hashlib.sha256((art/file).read_bytes()).hexdigest()==sha
stats={'nodes':len(nodes),'chains':len(m['chains']),'segments':len(preview)//2,'measurements':len(errors),
       'median':np.median(errors),'max':max(errors),'color_support':len(supported),'supported_median':np.median(supported),'offset_roundtrip_max':max(adjusted)}
save('verification.json',stats);print(stats)
(root/'index.html').write_text((root/'gallery.html.in').read_text().replace('/*DATA*/',json.dumps([m,o['curves']],ensure_ascii=False)))
