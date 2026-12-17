"""Round the free edges of nine pleats while preserving alpha37 fold tips."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import read_vrm, write_vrm

SHA = '599cd432716d92f822120039e2067091e748d605966dbb01cc5440693b71fe2f'

# UV-split front panels in order, from valley through midpoint to lip.
# The last column is the sag below the endpoint chord in millimetres.
PANELS = [
    (6935, 6933, 6932, 1.7), (7160, 7161, 7159, 2.3),
    (7139, 7140, 7138, 2.9), (7118, 7119, 7117, 2.5),
    (6530, 6526, 6525, 2.6), (6707, 6706, 6712, 2.9),
    (6819, 6817, 6816, 2.7), (6667, 6665, 6664, 2.2),
    (6872, 6870, 6869, 1.6),
]


def build(source, target):
    doc, raw = read_vrm(source, SHA)
    doc['extensions']['VRMC_vrm']['meta']['version'] = 'v01-alpha38'
    prim, = [p for m in doc['meshes'] for p in m['primitives'] if p['material'] == 9]

    def read(index):
        acc = doc['accessors'][index]
        view = doc['bufferViews'][acc['bufferView']]
        kind = {5123:'<u2', 5125:'<u4', 5126:'<f4'}[acc['componentType']]
        assert not acc.get('byteOffset') and 'byteStride' not in view
        return np.frombuffer(raw, kind, view['byteLength']//np.dtype(kind).itemsize,
                             view['byteOffset']).reshape(acc['count'], -1).copy()

    def replace(index, array):
        acc = doc['accessors'][index]
        view = doc['bufferViews'][acc['bufferView']]
        assert len(raw) % 4 == 0
        view.update(byteOffset=len(raw), byteLength=array.nbytes)
        acc['count'] = len(array)
        raw.extend(array.tobytes())

    data = {k:read(i) for k,i in prim['attributes'].items()}
    pos = data['POSITION']
    triangles = read(prim['indices']).reshape(-1, 3)
    extra = {key:[] for key in data}
    cuts = {}
    for left, mid, right, sag in PANELS:
        x0, y0 = pos[left,:2].astype(float)
        x1, y1 = pos[right,:2].astype(float)
        split = (pos[mid,0]-x0)/(x1-x0) if x0 < pos[mid,0] < x1 else .5

        def height(t):
            return y0 + (y1-y0)*t - .004*sag*t*(1-t)

        pos[mid,1] = height(split)
        for a,b in [(left,mid), (mid,right)]:
            edge = [a]
            for t in (.25, .5, .75):
                edge.append(len(pos)+len(extra['POSITION']))
                for key in ('POSITION', 'NORMAL', 'TEXCOORD_0'):
                    v = (1-t)*data[key][a] + t*data[key][b]
                    if key == 'POSITION':
                        v[1] = height(t*split if a == left else split+t*(1-split))
                    if key == 'NORMAL':
                        v /= np.linalg.norm(v)
                    extra[key].append(v)
                weights = {}
                for i, factor in [(a,1-t), (b,t)]:
                    for joint,w in zip(data['JOINTS_0'][i], data['WEIGHTS_0'][i]):
                        weights[joint] = weights.get(joint,0) + factor*float(w)
                pairs = sorted(weights.items(), key=lambda p:-p[1])[:4]
                joints, values = zip(*(pairs + [(0,0)]*(4-len(pairs))))
                extra['JOINTS_0'].append(joints)
                extra['WEIGHTS_0'].append(np.array(values)/sum(values))
            cuts[a,b] = edge + [b]

    # Each free edge belongs to exactly one triangle. Preserve its winding.
    faces = []
    for tri in triangles:
        for i in range(3):
            a,b,c = np.roll(tri,-i)
            if (a,b) in cuts:
                row = cuts.pop((a,b))
                faces.extend((u,v,c) for u,v in zip(row,row[1:]))
                break
        else:
            faces.append(tri)
    assert not cuts and len(faces) == len(triangles)+54
    for key,index in prim['attributes'].items():
        arr = np.vstack((data[key], np.asarray(extra[key], dtype=data[key].dtype)))
        if key == 'POSITION':
            doc['accessors'][index].update(min=arr.min(0).tolist(), max=arr.max(0).tolist())
        replace(index, arr)
    replace(prim['indices'], np.asarray(faces,dtype=triangles.dtype).reshape(-1,1))
    doc['buffers'][0]['byteLength'] = len(raw)
    write_vrm(target, doc, raw)


if __name__ == '__main__':
    build(*map(Path, sys.argv[sys.argv.index('--')+1:]))
