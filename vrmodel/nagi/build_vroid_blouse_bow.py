"""Nagi alpha33: gathered blouse sleeves and a folded teal bow."""
from pathlib import Path
import sys
import tempfile

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import read_vrm, write_vrm, smooth
from build_vroid_uniform import encode_png

SOURCE = "13dc2ec6906f895d68846d0c35f14487b4b55a4be23959e9e3f0726e144e582f"


def sleeves(p):
    x, y, z = p.T
    r = abs(x)
    center = 1.354 - .011 * smooth(r, .38, .54)
    depth = -.015 - .012 * smooth(r, .27, .36)
    upper = .090 * smooth(r, .155, .23) * (1 - smooth(r, .25, .32))
    puff = .26 * smooth(r, .329, .453) * (1 - smooth(r, .451, .492))
    cuff = .072 * smooth(r, .468, .501)
    scale = 1 + upper + puff - cuff
    fold = .0035 * np.exp(-((r - .342 - .36*(y-center))/.011)**2)
    pleat = .004 * np.cos(7*np.arctan2(z-depth, y-center)) * smooth(r,.426,.46)*(1-smooth(r,.46,.496))
    return np.column_stack((x, center+(y-center)*(scale+pleat/.043),
                            depth+(z-depth)*(1+.56*(scale-1)+pleat/.046)-fold))


def ribbon(p, ids):
    x, y, z = p.T
    r = abs(x)
    tail = (ids >= 8432) & (ids < 8462)
    wing = ids >= 8489
    fall = smooth(1.373-y, .001, .048) * tail
    flare = smooth(r,.009,.061) * wing
    u = x + np.sign(x)*fall*(.011 + .005*smooth(r,.004,.042))
    u -= np.sign(x)*flare*.006*(1-smooth(y,1.355,1.389))
    v = y - fall*(.016-.010*smooth(r,.007,.042)) - .010*flare*smooth(y,1.372,1.397)
    w = z + .021*fall + .004*flare + .004
    return np.column_stack((u,v,w))


def crease(x, y, start, end, width, bend=0):
    a,b=start
    c,d=end
    t=np.clip((x-a)/(c-a),0,1)
    line=b+(d-b)*t+bend*4*t*(1-t)
    return ((t>0)&(t<1))*(1-smooth(abs(y-line)-width*np.maximum(0,np.sin(np.pi*t))**.8, -.00014,.00042))


def blouse(rgb):
    rgb *= [.894,.866,.935]
    h,w=rgb.shape[:2]
    u=np.arange(w,dtype=np.float32)[None,:]/w
    u=np.maximum(u,1-u)
    v=np.arange(round(h*.206),dtype=np.float32)[:,None]/h
    top=rgb[:len(v)]
    tone=np.zeros((len(v),w),dtype=np.float32)
    # Paired tapered strokes across the upper arm, elbow and cuff gathers.
    for a,b,width,bend,strength in [
        ((.681,.128),(.773,.166),.0029,.005,.70),
        ((.715,.184),(.783,.162),.0036,-.005,.78),
        ((.791,.137),(.819,.172),.0046,-.012,1),
        ((.827,.176),(.898,.133),.0032,.002,.92),
        ((.889,.124),(.916,.140),.0025,.003,.71),
        ((.896,.174),(.914,.149),.005,-.010,1),
        ((.693,.063),(.793,.034),.003,.008,.70),
        ((.772,.037),(.809,.075),.004,.008,.93),
        ((.832,.031),(.901,.068),.003,-.004,.85),
        ((.893,.074),(.914,.044),.004,-.008,1)]:
        tone=np.maximum(tone,strength*crease(u,v,a,b,width,bend))
    tone+=.45*np.exp(-((u-.916)/.0012)**2)
    top-=tone[...,None]*[55,54,42]


def bow(rgb):
    h,w=rgb.shape[:2]
    x=np.abs((np.arange(w)[None,:]+.5)/w-.5)
    y=(np.arange(h)[:,None]+.5)/h
    face=(x<.27)&(y>.368)
    t=np.clip((.966-y)/.265,0,1)
    ridge=.191-.028*t+.015*np.sin(t*np.pi)
    shade=1-smooth(abs(x-ridge)-.016*np.sin(np.pi*t),-.002,.003)
    lower=smooth(x,.208,.264)
    color=np.array([37.,110.,139.])+np.zeros((h,w,1))
    color-=np.where(face,shade*30+lower*15+9*(1-t),0)[...,None]*[.63,1,1.1]
    color+=np.where(face,8*np.exp(-((x-.149)/.025)**2),0)[...,None]*[.8,1,1]
    tail=(x>.222)&(y>.60)&~((x<.27)&(y<.85))
    color-=np.where(tail,8+24*(1-smooth(y,.80,.93))+11*(1-smooth(x,.265,.30)),0)[...,None]*[.58,1,1.05]
    knot=(x<.08)&(y<.37)
    color+=np.where(knot,10-23*smooth(y,.20,.34)-15*smooth(x,.028,.049),0)[...,None]*[.65,1,1]
    color[(x>.275)&(y<.59)] *= [.53,.61,.66]
    rgb[:]=color


def build(source, target):
    doc, binary=read_vrm(source,SOURCE)
    doc['extensions']['VRMC_vrm']['meta']['version']='v01-alpha33'
    def array(index, dtype, columns):
        acc=doc['accessors'][index]
        view=doc['bufferViews'][acc['bufferView']]
        offset=view.get('byteOffset',0)+acc.get('byteOffset',0)
        width=np.dtype(dtype).itemsize
        return np.ndarray((acc['count'],columns),dtype,binary,offset,
                          (view.get('byteStride',width*columns),width))
    for k in (8,12):
        prim,=[p for m in doc['meshes'] for p in m['primitives'] if p['material']==k]
        i=prim['indices']
        ids=np.unique(array(i,{5123:'<u2',5125:'<u4'}[doc['accessors'][i]['componentType']],1))
        idx=prim['attributes']['POSITION']
        pos=array(idx,'<f4',3)
        norm=array(prim['attributes']['NORMAL'],'<f4',3)
        if k==8:
            ids=ids[abs(pos[ids,0])>.145]
        else:
            assert (ids.min(),ids.max(),len(ids))==(8398,8598,201)
        shape=sleeves if k==8 else lambda p:ribbon(p,ids)
        old=pos[ids].astype(float)
        pos[ids]=shape(old)
        jac=np.stack([(shape(old+d)-shape(old-d))/2e-5 for d in np.eye(3)*1e-5],axis=2)
        n=np.linalg.solve(jac.transpose(0,2,1),norm[ids,...,None])[...,0]
        norm[ids]=n/np.linalg.norm(n,axis=1)[:,None]
        doc['accessors'][idx].update(min=pos.min(0).tolist(),max=pos.max(0).tolist())
        mat=doc['materials'][k]
        toon=mat['extensions']['VRMC_materials_mtoon']
        toon['shadeColorFactor']=[.58,.56,.73] if k==8 else [.43,.55,.68]
        toon['outlineColorFactor']=[.063,.05,.10] if k==8 else [.009,.026,.052]
        tex=mat['pbrMetallicRoughness']['baseColorTexture']['index']
        view=doc['bufferViews'][doc['images'][doc['textures'][tex]['source']]['bufferView']]
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp,'fabric.png')
            start=view['byteOffset']
            path.write_bytes(binary[start:start+view['byteLength']])
            image=bpy.data.images.load(str(path))
            image.colorspace_settings.name='Non-Color'
            w,h=image.size
            pixels=np.empty(w*h*4,dtype=np.float32)
            image.pixels.foreach_get(pixels)
            rgba=pixels.reshape(h,w,4)[::-1].copy()*255
            bpy.data.images.remove(image)
            (blouse if k==8 else bow)(rgba[...,:3])
            assert np.isfinite(rgba).all()
            png=encode_png(np.rint(np.clip(rgba,0,255)).astype(np.uint8))
        del pos,norm
        binary.extend(bytes(-len(binary)%4))
        view.update(byteOffset=len(binary),byteLength=len(png))
        binary.extend(png)
    binary.extend(bytes(-len(binary)%4))
    doc['buffers'][0]['byteLength']=len(binary)
    write_vrm(target,doc,binary)


if __name__=='__main__':
    build(*map(Path,sys.argv[sys.argv.index('--')+1:]))
