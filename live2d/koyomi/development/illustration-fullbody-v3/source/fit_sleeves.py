"""Extract the new upper sleeve art and align it to the existing joint axes."""
from pathlib import Path
from PIL import Image
from psd_tools import PSDImage
import cv2
import numpy as np
import json
import sys

base=Path(sys.argv[1])
reference=base.parent.parent/'full-body-hands/arms-open-upper-sleeve-reference'
src=np.asarray(Image.open(reference/'koyomi-arms-open-front.png').convert('RGB'),dtype=np.uint8)
guide=json.loads((reference/'upper-sleeve-guide.json').read_text())
model=json.loads((base/'parts.json').read_text())
height,width=src.shape[:2]
yy,xx=np.indices((height,width),dtype=np.float32)
positions=np.stack((xx,yy),axis=-1)
r,g,b=src.astype(np.int16).transpose(2,0,1)
paint=np.uint8((r-g>20)&(r-b>21)|(np.max(src,axis=2)<146))*255
paint=cv2.morphologyEx(paint,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
visible_modes={'mouth_open','eye_closed_R','eye_closed_L','hand_1','hand_2','hand_3','cheek'}

def polygon(points):
    canvas=np.zeros((height*2,width*2),np.uint8)
    cv2.fillPoly(canvas,[np.rint(np.array(points)*2).astype(np.int32)],255)
    return cv2.resize(canvas,(width,height),interpolation=cv2.INTER_AREA)

def basis(start,end):
    d=np.asarray(end,dtype=np.float32)-np.asarray(start,dtype=np.float32)
    n=np.array([-d[1],d[0]])
    return d/np.linalg.norm(d),n/np.linalg.norm(n),np.linalg.norm(d)

def affine(side,reference):
    s,e=np.asarray(reference['shoulder']),np.asarray(reference['elbow'])
    dst_s=np.asarray(model['axes']['Shoulder'+side])
    dst_e=np.asarray(model['axes']['Elbow'+side])
    u,n,length=basis(s,e)
    v,m,target_length=basis(dst_s,dst_e)
    # Retain the new art's width profile. The constant transverse scale only
    # matches the larger new drawing to the scale of the existing sleeves.
    cross_scale=.87
    linear=np.outer(v,u)*(target_length/length)+np.outer(m,n)*cross_scale
    affine_map=np.column_stack((linear,dst_s-linear@s))
    return affine_map,cross_scale

def encode(image):
    colors=image.copy()
    colors[:,:,:3]/=np.maximum(colors[:,:,3:],1e-6)
    return np.uint8(np.rint(np.clip(colors,0,1)*255))

def sleeve(side,ref):
    seam=ref['seam']
    if side=='R':polygon_xy=seam+[(313,531),(284,536),(249,516),(234,479),(263,422),(312,351),(346,318),(383,315)]
    else:polygon_xy=seam+[(708,535),(741,534),(777,513),(794,470),(765,418),(713,347),(675,320),(645,314)]
    contour=np.minimum(paint,polygon(polygon_xy))
    # Extend the fabric a short distance past the joint, with a rounded end
    # that disappears under the forearm. Keep the source sleeve's shape
    # through the proximal and central sections.
    u,n,_=basis(ref['shoulder'],ref['elbow'])
    delta=positions-np.asarray(ref['elbow'],dtype=np.float32)
    along=delta@u; across=delta@n
    end=np.sqrt(np.square(across/40)+np.square(np.maximum(along+1,0)/22))
    limiter=np.clip((1-end)*29+.55,0,1)
    soft=np.clip((along+31)/28,0,1)
    soft=soft*soft*(3-2*soft)
    contour=np.uint8(np.rint(contour*(1-soft+soft*limiter)))
    alpha=cv2.GaussianBlur(contour,(3,3),.50)
    rgba=np.dstack((src,alpha)).astype(np.float32)/255
    rgba[:,:,:3]*=rgba[:,:,3:]
    mapping,scale=affine(side,ref)
    aligned=cv2.warpAffine(rgba,mapping,(width,height),flags=cv2.INTER_LINEAR)

    # Use the previous painting only at the two splice points. Reuse its
    # shoulder cap and the final rim hidden under the forearm; the rest is
    # the newly extracted upper sleeve. The blend is baked into the texture.
    original=Image.new('RGBA',(width,height))
    item=next(p for p in model['parts'] if p['image']=='UpperSleeve'+side)
    original.paste(Image.open(base/'layers'/f'UpperSleeve{side}.png'),tuple(item['xy']))
    before=np.asarray(original).astype(np.float32)/255
    before[:,:,:3]*=before[:,:,3:]
    shoulder=np.asarray(model['axes']['Shoulder'+side],dtype=np.float32)
    elbow=np.asarray(model['axes']['Elbow'+side],dtype=np.float32)
    v,_,length=basis(shoulder,elbow)
    fraction=((positions-shoulder)@v)/length
    def smooth(x):
        x=np.clip(x,0,1)
        return x*x*(3-2*x)
    weight=smooth((fraction+.047)/.237)*smooth((.916-fraction)/.24)
    # Remove weak double outlines where the two cutouts are composited.
    splice=before*(1-weight[:,:,None])+aligned*weight[:,:,None]
    a=splice[:,:,3].copy()
    moving=np.sin(np.pi*weight)**2
    edge=smooth((a-.45)/.15)
    alpha=a*(1-moving)+edge*moving
    splice[:,:,:3]*=alpha[:,:,None]/np.maximum(a[:,:,None],1e-6)
    splice[:,:,3]=alpha
    return Image.fromarray(encode(splice)),mapping,scale

parts=model['parts']
adjustments={}
for side,ref in guide['arms'].items():
    piece,mapping,scale=sleeve(side,ref)
    bbox=piece.getbbox()
    piece.crop(bbox).save(f'layers/UpperSleeve{side}.png')
    item=next(p for p in parts if p['image']=='UpperSleeve'+side)
    x,y,bx,by=bbox
    item.update(xy=[x,y],width=bx-x,height=by-y)
    adjustments[side]={'affineSourceToV2Canvas':mapping.tolist(),
      'transverseScale':scale,'sourceShoulderAndElbowXY':[ref['shoulder'],ref['elbow']],
      'destinationShoulderAndElbowXY':[model['axes']['Shoulder'+side],model['axes']['Elbow'+side]]}
model['upperSleeveRegistration']=adjustments
Path('parts.json').write_text(json.dumps(model,ensure_ascii=False,indent=2)+'\n')
doc=PSDImage.new('RGB',(width,height),(255,255,255))
neutral=Image.new('RGBA',(width,height))
with Path('parts.tsv').open('w') as tsv:
    for p in parts:
        image=Image.open('layers/'+p['image']+'.png').convert('RGBA')
        x,y=p['xy']
        layer=doc.create_pixel_layer(image,name=p['image'],top=y,left=x)
        layer.visible=p['mode'] not in visible_modes
        if layer.visible:neutral.alpha_composite(image,(x,y))
        tsv.write('\t'.join(map(str,[p['image'],x,y,p['width'],p['height'],p['axis'],p['mode']]))+'\n')
doc.save('koyomi-illustration-v3-parts.psd')
neutral.save('neutral.png')
