"""Refine Nagi's lower face, profile and eye makeup on the alpha40 VRM."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_face_refinement import read_vrm, smooth, write_vrm, recolor

SHA = '2ec1612b77f7ed429c7ea7b052725c55e09f96fe670a696db9676b1a159ce378'


def contour(p):
    x,y,z = (p*1000).T
    ax = abs(x)
    front = smooth(z,-25,30)
    # Taper the cheek below the eye without moving the ear or the orbit.
    cheek = smooth(y,1445,1487)*(1-smooth(y,1487,1518))
    side = smooth(ax,15,55)*(1-smooth(ax,76,93))
    u = x - np.sign(x)*8.3*front*side*cheek
    chin = (1-smooth(y,1431,1468))*smooth(z,6,44)*np.exp(-(x/25)**2)
    center = (1-smooth(ax,11,38))*smooth(z,26,65)
    mouth = smooth(y,1445,1460)*(1-smooth(y,1470,1491))
    nose = smooth(y,1469,1485)*(1-smooth(y,1489,1515))
    eye = smooth(ax,6,23)*smooth(z,8,37)*smooth(y,1500,1517)*(1-smooth(y,1547,1564))
    v = y + .098*(y-1530)*eye - 5.4*chin + center*(4.4*mouth+8.7*nose)
    w = z - 3.2*nose*center*smooth(z,71,89) - 1.3*chin - 2.4*center*mouth
    return np.column_stack((u,v,w))*.001


def normals(p,n):
    axes = np.eye(3)*1e-6
    jac = np.stack([(contour(p+d)-contour(p-d))/2e-6 for d in axes],axis=2)
    assert np.linalg.det(jac).min() > .1
    values = np.linalg.solve(jac.transpose(0,2,1),n[...,None])[...,0]
    return values/np.maximum(np.linalg.norm(values,axis=1)[:,None],1e-12)


def build(source,target):
    model,binary = read_vrm(source,SHA)
    model['extensions']['VRMC_vrm']['meta']['version'] = 'v01-alpha41'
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
        arr[:] = val
        acc = model['accessors'][i]
        if 'min' in acc:
            acc.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())

    attrs = face['attributes']
    p = array(attrs['POSITION']).astype(float)
    n = array(attrs['NORMAL']).astype(float)
    q = contour(p)
    new_n = normals(p,n)
    store(attrs['POSITION'],q)
    store(attrs['NORMAL'],new_n)
    for target_map in face['targets']:
        i = target_map['POSITION']
        posed = p+array(i)
        store(i,contour(posed)-q)
        if 'NORMAL' in target_map:
            j = target_map['NORMAL']
            store(j,normals(posed,n+array(j))-new_n)
    # Darken the upper lash and keep the warm skin hue of the drawing.
    recolor(model,binary,6,[(12,10,19),(23,19,31),(34,27,43),
                            (143,103,102),(245,198,177),(255,234,211)])
    skin = model['materials'][3]
    skin['pbrMetallicRoughness']['baseColorFactor'] = [1,.911,.875,1]
    skin['extensions']['VRMC_materials_mtoon']['shadeColorFactor'] = [.97,.742,.725]
    binary.extend(bytes(-len(binary)%4))
    model['buffers'][0]['byteLength'] = len(binary)
    write_vrm(target,model,binary)


if __name__ == '__main__':
    build(*map(Path,sys.argv[sys.argv.index('--')+1:]))
