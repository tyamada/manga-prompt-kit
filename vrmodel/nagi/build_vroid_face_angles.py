"""Nagi alpha42. Fit the jaw, nose and ears to the multi-view drawings."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import read_vrm, smooth, write_vrm

SHA = '2ec1612b77f7ed429c7ea7b052725c55e09f96fe670a696db9676b1a159ce378'


def sculpt(points):
    x,y,z = (points*1000).T
    a = abs(x)
    # Preserve the orbit. Taper the lower cheek and lift the rear jaw.
    lower = 1-smooth(y,1472,1514)
    jaw = lower*smooth(y,1435,1487)*smooth(a,22,63)
    cheek = jaw*smooth(z,0,27)
    corner = jaw*smooth(z,0,22)*(1-smooth(z,25,60))
    # Give the chin more projection from oblique angles and a rounded tip.
    tip = (1-smooth(y,1430,1466))*smooth(z,12,50)
    point = tip*np.exp(-(x/24)**2)
    center = (1-smooth(a,10,36))*smooth(z,22,62)
    bridge = smooth(y,1466,1485)*(1-smooth(y,1489,1514))*center
    lip = smooth(y,1442,1461)*(1-smooth(y,1466,1486))*center
    # Extend the lobe down, and bring the ear bowl out from behind the side hair.
    ear = (smooth(a,73,93)*(1-smooth(z,-18,0))*
           smooth(y,1468,1500)*(1-smooth(y,1540,1568)))
    u = x-np.sign(x)*(4.2*cheek+.6*corner)+np.sign(x)*1.1*ear
    v = y-5.2*point+1.8*corner+7.2*bridge+2*lip+ear*(.22*(y-1536)-1.3)
    w = z+6.8*tip*np.exp(-(x/44)**2)+2.6*bridge+1.6*lip+3.8*ear
    return np.column_stack((u,v,w))*.001


def transport(p,n):
    axes = np.eye(3)*1e-6
    jac = np.stack([(sculpt(p+d)-sculpt(p-d))/2e-6 for d in axes],axis=2)
    assert np.linalg.det(jac).min() > .05
    values = np.linalg.solve(jac.transpose(0,2,1),n[...,None])[...,0]
    unit = values/np.maximum(np.linalg.norm(values,axis=1)[:,None],1e-12)
    return np.where((np.abs(jac-np.eye(3)).max(axis=(1,2))<1e-8)[:,None],n,unit)


def build(source,target):
    model,binary = read_vrm(source,SHA)
    model['extensions']['VRMC_vrm']['meta']['version'] = 'v01-alpha42'
    face, = [p for m in model['meshes'] for p in m['primitives'] if p['material']==3]

    def array(i):
        acc = model['accessors'][i]
        view = model['bufferViews'][acc['bufferView']]
        assert acc['type']=='VEC3' and acc['componentType']==5126
        return np.ndarray((acc['count'],3),'<f4',binary,
                          view.get('byteOffset',0)+acc.get('byteOffset',0),
                          (view.get('byteStride',12),4))

    def store(i,val):
        arr = array(i)
        assert np.isfinite(val).all()
        arr[:] = val
        acc = model['accessors'][i]
        if 'min' in acc:
            acc.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())

    attrs = face['attributes']
    p = array(attrs['POSITION']).astype(float)
    n = array(attrs['NORMAL']).astype(float)
    q = sculpt(p)
    new_n = transport(p,n)
    store(attrs['POSITION'],q)
    store(attrs['NORMAL'],new_n)
    for morph in face['targets']:
        i = morph['POSITION']
        posed = p+array(i)
        store(i,sculpt(posed)-q)
        if 'NORMAL' in morph:
            j = morph['NORMAL']
            store(j,transport(posed,n+array(j))-new_n)
    write_vrm(target,model,binary)


if __name__ == '__main__':
    build(*map(Path,sys.argv[sys.argv.index('--')+1:]))
