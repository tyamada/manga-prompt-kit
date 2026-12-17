"""Balance the outer pleats and shape the folded hem of Nagi alpha36."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import read_vrm, write_vrm, smooth

SHA = 'd33d2d3a54fdc414da4ef30366a3087d387b7c83ae90a15345a3f41674ab19df'


def reshape(p,uv):
    x,y,z=p.T
    # Re-space outer folds gradually below the waistband, in millimetres.
    shift=np.interp(x,[-175,-155,-131,-106,-78,-45,0,45,81,121,148,178],
                    [0,-8,-17,-16,-2,-1,0,-1,-2,0,2,0])
    u=x+shift*smooth(z,24,104)*(1-smooth(y,827,1087))
    # Trace the front hem in UV order. Each return starts higher than
    # the lip of the panel before it. Keep coincident UV splits together.
    v=y.copy()
    rim=(uv[:,1]>.97)&(uv[:,0]>.26)&(uv[:,0]<.69)
    keys,inv=np.unique(uv[rim,0].round(5),return_inverse=True)
    heights=[816,820,813,808,812,805,799,805,799,794,801,795,
             790.3,797,793,791,797,793,793,799,796,797,803,803,805,811,813,817,819]
    assert len(keys)==len(heights)
    v[rim]=np.array(heights)[inv]
    return np.column_stack((u,v,z))


def build(source,target):
    doc,raw=read_vrm(source,SHA)
    doc['extensions']['VRMC_vrm']['meta']['version']='v01-alpha37'

    def read(index,cols):
        a=doc['accessors'][index]
        view=doc['bufferViews'][a['bufferView']]
        kind={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        width=np.dtype(kind).itemsize
        return np.ndarray((a['count'],cols),kind,raw,
                          view.get('byteOffset',0)+a.get('byteOffset',0),
                          (view.get('byteStride',cols*width),width))

    prim,=[p for m in doc['meshes'] for p in m['primitives'] if p['material']==9]
    ids=np.unique(read(prim['indices'],1))
    pos=read(prim['attributes']['POSITION'],3)
    normals=read(prim['attributes']['NORMAL'],3)
    p=pos[ids].astype(float)*1000
    q=reshape(p,read(prim['attributes']['TEXCOORD_0'],2)[ids])
    pos[ids]=q/1000
    # Rotate the authored split normals by the local change in face orientation.
    faces=np.searchsorted(ids,read(prim['indices'],1).reshape(-1,3))

    def surface(points):
        a,b,c=points[faces].transpose(1,0,2)
        area=np.cross(b-a,c-a)
        sums=np.zeros_like(points)
        for corners in faces.T:
            np.add.at(sums,corners,area)
        return sums/np.linalg.norm(sums,axis=1)[:,None]

    old,new=surface(p),surface(q)
    axis=np.cross(old,new)
    cosine=(old*new).sum(1,keepdims=True)
    assert np.all(cosine>0)
    n=normals[ids].astype(float)
    turn=np.cross(axis,n)
    n+=turn+np.cross(axis,turn)/(1+cosine)
    normals[ids]=n/np.linalg.norm(n,axis=1)[:,None]
    doc['accessors'][prim['attributes']['POSITION']].update(
        min=pos.min(0).tolist(),max=pos.max(0).tolist())
    write_vrm(target,doc,raw)


if __name__=='__main__':
    build(*map(Path,sys.argv[sys.argv.index('--')+1:]))
