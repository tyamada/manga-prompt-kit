"""Fit Nagi's hem and centre a pleat panel using the existing fold topology."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import read_vrm, write_vrm, smooth

SHA = '7acc4a28353f06f7a55971fe55ae7c848c9ad9d6dbd90a3263fe0b3d2cf20757'


def reshape(p):
    x,y,z=p.T
    # Section centres and width/depth ratios measured in the rest pose.
    levels=[780,860,920,970,1010,1065,1096,1133]
    centre=np.interp(y,levels,[7,12,17,17,19,28,37,43])
    ratio=np.interp(y,levels,[1.30,1.27,1.25,1.24,1.27,1.35,1.42,1.45])
    # Move the valleys and ridges together by roughly half a pleat.
    angle=(.153 + .004*smooth(y,995,1098))*smooth(z,10,106)
    radius=z-centre
    u=x*np.cos(angle)+radius*ratio*np.sin(angle)
    w=centre+radius*np.cos(angle)-x*np.sin(angle)/ratio
    # Keep the middle panels broad, taper the outer faces progressively.
    fall=1-smooth(y,803,976)
    edge=smooth(abs(u),35,199)
    u=u*(1-fall*(-.055+.198*edge))-fall*3.2+fall*5*smooth(z,90,139)
    u+=np.sign(u)*smooth(abs(u),102,141)*smooth(y,822,918)*(1-smooth(y,964,1030))*.8
    lift=(8.5+6*smooth(abs(u),95,172))*(1-smooth(y,810,975))
    # Restore clearance in the valley that sweeps over the thigh during turns.
    w+=13*smooth(z,75,130)*np.exp(-((u-79)/46)**2)*(1-smooth(y,850,957))
    return np.column_stack((u,y+lift,w))


def build(source,target):
    doc,raw=read_vrm(source,SHA)
    doc['extensions']['VRMC_vrm']['meta']['version']='v01-alpha36'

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
    pos[ids]=reshape(p)/1000
    jac=np.stack([(reshape(p+d)-reshape(p-d))/.02 for d in np.eye(3)*.01],axis=2)
    assert np.all(np.linalg.det(jac)>0)
    n=np.linalg.solve(jac.transpose(0,2,1),normals[ids,:,None])[...,0]
    normals[ids]=n/np.linalg.norm(n,axis=1)[:,None]
    doc['accessors'][prim['attributes']['POSITION']].update(
        min=pos.min(0).tolist(),max=pos.max(0).tolist())
    write_vrm(target,doc,raw)


if __name__=='__main__':
    build(*map(Path,sys.argv[sys.argv.index('--')+1:]))
