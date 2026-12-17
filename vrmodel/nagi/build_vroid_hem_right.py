"""Soften the three pronounced arcs on the viewer's right of Nagi alpha38."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import read_vrm, write_vrm

SHA = '2550136afaefb936a5e6dfc4637aa8efc169d5ae738ac43af0b8de8874e55aeb'

# First split vertex, valley, middle, lip, old and new sag (mm).
PANELS = [
    (9193, 6707, 6706, 6712, 2.9, 1.7),
    (9199, 6819, 6817, 6816, 2.7, 1.5),
    (9205, 6667, 6665, 6664, 2.2, 1.2),
]


def build(source, target):
    doc, raw = read_vrm(source, SHA)
    prim, = [p for m in doc['meshes'] for p in m['primitives'] if p['material'] == 9]
    acc = doc['accessors'][prim['attributes']['POSITION']]
    view = doc['bufferViews'][acc['bufferView']]
    offset = view['byteOffset'] + acc.get('byteOffset', 0)
    pos = np.ndarray((acc['count'], 3), '<f4', raw, offset)
    for first, left, middle, right, old, new in PANELS:
        inner = [first, first+1, first+2, middle, first+3, first+4, first+5]
        x0, y0 = pos[left, :2].astype(float)
        x1, y1 = pos[right, :2].astype(float)
        t = (pos[inner, 0].astype(float)-x0)/(x1-x0)
        assert 0 < t[0] < t[-1] < 1 and np.all(np.diff(t) > 0)
        chord = y0 + t*(y1-y0)
        arc = .004*t*(1-t)
        assert np.allclose(pos[inner, 1], chord-old*arc, atol=2e-7, rtol=0)
        pos[inner, 1] = chord-new*arc
    assert np.allclose(pos.min(0), acc['min']) and np.allclose(pos.max(0), acc['max'])
    doc['extensions']['VRMC_vrm']['meta']['version'] = 'v01-alpha39'
    write_vrm(target, doc, raw)


if __name__ == '__main__':
    build(*map(Path, sys.argv[sys.argv.index('--')+1:]))
