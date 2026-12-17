"""Nagi alpha35. Fit the waistband over the blouse and shade the existing pleats."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import read_vrm, write_vrm, smooth
from build_vroid_uniform import encode_png

SHA = '070f823bfc75caa1948667cf5290f01f41aabca440071f29fa99b1939bba1342'


def waist(p):
    x,y,z=p.T
    # Preserve the entire hem and ease the rise out before the hips.
    rise=smooth(y,985,1084)*(14+4*smooth(y,1083,1114))
    flatten=smooth(y,1097,1113)*np.clip(y-1114,0,18)*.57
    side=1+.036*smooth(y,1014,1094)+.029*smooth(y,1094,1114)
    return np.column_stack((x*side, y+rise-flatten, z+1*smooth(y,1030,1112)*smooth(z,30,100)))


def tuck(p):
    x,y,z=p.T
    amount=1-smooth(y,1126,1153)
    return np.column_stack((x*(1-(.128+.116*(1-smooth(z,10,49)))*amount),y,z*(1-.015*amount)))


def cloth(uv):
    # UV rows run from the top of the pleats to the lower edge.
    levels=[.412,.4835,.5924,.6811,.7773,.868,.980]
    rows=[]
    for v in levels:
        row=np.unique(uv[abs(uv[:,1]-v)<.004,0].round(5))
        assert len(row) in (21,61), (v,len(row))
        rows.append(row if len(row)==21 else row[::3])
    w,h=2048,1024
    u=(np.arange(w)[None,:]+.5)/w
    v=(np.arange(h)[:,None]+.5)/h
    depth=smooth(v,.395,.975)
    shadow=np.zeros((h,w))
    glint=np.zeros_like(shadow)
    for col in np.array(rows).T:
        seam=np.interp(v,levels,col)
        d=u-seam
        # A dark crease with a widening, two-tone inner plane.
        line=1-smooth(abs(d),.00052,.00155)
        recess=smooth(d,-.001,0)*(1-smooth(d,.0005+.0049*depth,.0018+.0061*depth))
        shadow=np.maximum(shadow,25*line+16*recess)
        glint=np.maximum(glint,np.exp(-((d+.003)/.0018)**2)*4)
    tone=2*np.cos(v*11)-3*depth+glint-shadow
    tone=np.where(v<.396, -2+3*np.cos((v-.37)*48), tone)
    tone-=25*np.exp(-((v-.393)/.0027)**2)+19*np.exp(-((v-.328)/.0035)**2)
    tone-=6*(1-smooth(v,.40,.47))*smooth(v,.39,.40)
    rgb=np.array([58.,56.,74.])+tone[...,None]*[.90,.86,1.]
    rgba=np.full((h,w,4),255,dtype=np.uint8)
    rgba[:,:,:3]=np.rint(np.clip(rgb,0,255))
    return encode_png(rgba)


def build(source,target):
    doc,raw=read_vrm(source,SHA)
    doc['extensions']['VRMC_vrm']['meta']['version']='v01-alpha35'

    def read(index,cols):
        a=doc['accessors'][index]
        view=doc['bufferViews'][a['bufferView']]
        kind={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        width=np.dtype(kind).itemsize
        return np.ndarray((a['count'],cols),kind,raw,
                          view.get('byteOffset',0)+a.get('byteOffset',0),
                          (view.get('byteStride',cols*width),width))

    for material,shape in [(8,tuck),(9,waist)]:
        prim,=[p for m in doc['meshes'] for p in m['primitives'] if p['material']==material]
        ids=np.unique(read(prim['indices'],1))
        if material==8:
            ids=ids[(ids>=4567)&(ids<5284)]
        pos=read(prim['attributes']['POSITION'],3)
        normals=read(prim['attributes']['NORMAL'],3)
        p=pos[ids].astype(float)*1000
        pos[ids]=shape(p)/1000
        jac=np.stack([(shape(p+d)-shape(p-d))/.02 for d in np.eye(3)*.01],axis=2)
        n=np.linalg.solve(jac.transpose(0,2,1),normals[ids,:,None])[...,0]
        if material==8:
            n=.83*normals[ids]+.17*n/np.linalg.norm(n,axis=1)[:,None]
        normals[ids]=n/np.linalg.norm(n,axis=1)[:,None]
        doc['accessors'][prim['attributes']['POSITION']].update(
            min=pos.min(0).tolist(),max=pos.max(0).tolist())
        del pos,normals
    png=cloth(read(prim['attributes']['TEXCOORD_0'],2)[ids])
    mat=doc['materials'][9]
    toon=mat['extensions']['VRMC_materials_mtoon']
    toon['outlineColorFactor']=[.007,.006,.015]
    toon['shadeColorFactor']=[.53,.53,.70]
    tex=mat['pbrMetallicRoughness']['baseColorTexture']['index']
    view=doc['bufferViews'][doc['images'][doc['textures'][tex]['source']]['bufferView']]
    raw.extend(bytes(-len(raw)%4))
    view.update(byteOffset=len(raw),byteLength=len(png))
    raw.extend(png)
    raw.extend(bytes(-len(raw)%4))
    doc['buffers'][0]['byteLength']=len(raw)
    write_vrm(target,doc,raw)


if __name__=='__main__':
    build(*map(Path,sys.argv[sys.argv.index('--')+1:]))
