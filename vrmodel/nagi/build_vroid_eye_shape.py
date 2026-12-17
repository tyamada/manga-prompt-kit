"""Nagi alpha43. Fit both eyelid margins to the multi-view drawings."""
from pathlib import Path
import sys, tempfile
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import read_vrm, smooth, write_vrm
from build_vroid_uniform import encode_png

SHA = '37072860287d50e48d60fd95fbaa390f15fcb70f268ac1d903ccaa5476a1de0f'


def sculpt(points):
    x,y,z = (points*1000).T
    a = abs(x)
    h = y-1530
    # A common smooth map for skin, whites, lashes and the iris.
    orbit = (smooth(a,10,23)*(1-smooth(a,76,89))*smooth(z,18,40)
             *smooth(h,-26,-10)*(1-smooth(h,11,21)))
    outer = smooth(a,48,73)
    inner = 1-smooth(a,23,37)
    upper = smooth(h,-2,5)
    lower = 1-smooth(h,-9,-2)
    lift = 2.45*outer-1.0*inner
    top = 2.05-1.15*smooth(h,6,11)
    bottom = 1.35+.82*(1-smooth(a,33,45))+.22*smooth(a,49,58)
    v = y+orbit*(lift+upper*top-lower*bottom)
    u = x-np.sign(x)*orbit*(1.7*inner+2.0*outer)
    return np.column_stack((u,v,z))*.001


def paint(model,binary):
    for k in [6,1,2]:
        mat = model['materials'][k]
        idx = mat['pbrMetallicRoughness']['baseColorTexture']['index']
        img = model['images'][model['textures'][idx]['source']]
        view = model['bufferViews'][img['bufferView']]
        start = view['byteOffset']
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp,'source.png')
            path.write_bytes(binary[start:start+view['byteLength']])
            im = bpy.data.images.load(str(path))
            im.colorspace_settings.name = 'Non-Color'
            w,h = im.size
            raw = np.empty(w*h*4,dtype=np.float32)
            im.pixels.foreach_get(raw)
            rgba = raw.reshape(h,w,4)[::-1].copy()*255
            bpy.data.images.remove(im)
        yy,xx = np.mgrid[:h,:w].astype(float)
        yy /= h
        xx /= w
        if k == 6:
            # Keep the cut of the lash, but separate the lid crease and fine lower edge.
            rgb = rgba[:,:,:3]
            tone = rgb.mean(axis=2)
            ink = np.clip(.16*tone,2,17)
            mask = (yy>.21)&(yy<.482)&(tone<155)
            rgb[mask] = ink[mask,None]+np.array([3,1,10])
            rgba[:,:,3] *= 1-.44*smooth(yy,.48,.51)
            rgba[:,:,3] *= .65+.35*smooth(yy,.18,.24)
        elif k == 1:
            # Keep the iris boundary and blue-violet palette. Simplify the
            # concentric rings so the vertical pupil reads at small sizes.
            dx = (xx%0.5-.25)/.112
            dy = (yy-.508)/.255
            rad = np.hypot(dx,dy)
            base = np.array([63,55,110])+smooth(dy,-.46,.47)[:,:,None]*[88,83,79]
            light = 1-smooth(np.hypot(dx/.67,(dy-.66)/.31),.8,1.12)
            base += light[:,:,None]*[39,39,31]
            rim = smooth(rad,.81,.95)
            pupil = 1-smooth(np.hypot(dx/.196,(dy+.018)/.281),.85,1.06)
            depth = np.maximum(rim,pupil)[:,:,None]
            rgba[:,:,:3] = base*(1-depth)+np.array([20,15,43])*depth
        else:
            # Two clean catchlights anchored to the existing iris overlay.
            dx = xx%0.5-.25
            large = ((dx+.048)/.020)**2+((yy-.430)/.051)**2
            small = ((dx-.052)/.009)**2+((yy-.457)/.026)**2
            rgba[:,:,:3] = 255
            rgba[:,:,3] = 255*(1-smooth(np.minimum(large,small),.56,1.12))
        data = encode_png(np.clip(np.rint(rgba),0,255).astype(np.uint8))
        view.update(byteOffset=len(binary),byteLength=len(data))
        binary.extend(data)
        binary.extend(bytes(-len(binary)%4))
    model['buffers'][0]['byteLength'] = len(binary)


def transport(p,n):
    axes = np.eye(3)*1e-6
    jac = np.stack([(sculpt(p+d)-sculpt(p-d))/2e-6 for d in axes],axis=2)
    assert np.linalg.det(jac).min() > .05
    values = np.linalg.solve(jac.transpose(0,2,1),n[...,None])[...,0]
    unit = values/np.maximum(np.linalg.norm(values,axis=1)[:,None],1e-12)
    return np.where((np.abs(jac-np.eye(3)).max(axis=(1,2))<1e-8)[:,None],n,unit)


def build(source,target):
    model,binary = read_vrm(source,SHA)
    model['extensions']['VRMC_vrm']['meta']['version'] = 'v01-alpha43'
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
    paint(model,binary)
    write_vrm(target,model,binary)


if __name__ == '__main__':
    build(*map(Path,sys.argv[sys.argv.index('--')+1:]))
