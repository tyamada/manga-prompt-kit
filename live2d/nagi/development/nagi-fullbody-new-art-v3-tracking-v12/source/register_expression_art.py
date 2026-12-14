"""Register the five v2 direction drawings and transfer frontal expression art."""
import json
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
V10=ROOT.with_name(ROOT.name.removesuffix("12")+"10")
sys.path.insert(0,str(V10/"source"))
from compare_face_and_uniform import LANDMARKS, audit, tracking, label, BG, CREDIT
from compare_expression_originals import face_art

ART_DIR=ROOT/"art"
ANGLES=audit.ANGLES
STEMS=audit.STEMS
EXPRESSIONS=("neutral","thinking-100","surprise-100","relieved-100")
CAPTIONS=("通常顔","少し考える","静かに驚く","安心して笑う")
BOX=(207,39,438,269)
REFERENCE=LANDMARKS[0][0]


def smooth(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)


def clothing_offsets(angle):
    source=LANDMARKS[angle][0]
    knot=np.array(REFERENCE[5],dtype=float)-source[5]
    collar=np.array(REFERENCE[4],dtype=float)-source[4]
    return knot,collar


def registration_at(angle,y):
    knot,collar=clothing_offsets(angle)
    return knot+(collar-knot)*np.exp(-.5*((y-REFERENCE[4][1])/8)**2)


def apply_registration(frame,angle):
    rgb=np.asarray(frame)
    yy,xx=np.indices(rgb.shape[:2],dtype=np.float32)
    knot,collar=clothing_offsets(angle)
    f=np.exp(-.5*((yy-REFERENCE[4][1])/8)**2)
    dx=knot[0]+(collar[0]-knot[0])*f
    dy=knot[1]+(collar[1]-knot[1])*f
    return cv2.remap(rgb,xx-dx.astype(np.float32),yy-dy.astype(np.float32),
                     cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)


def reference_point(angle,index):
    x,y=LANDMARKS[angle][0][index]
    dx,dy=registration_at(angle,y)
    return (float(x+dx),float(y+dy))


def directional_hair(frame):
    # Find hair ink anchored above the eyes so the iris is still editable.
    r,g,b=frame[72:176,236:411].astype(int).transpose(2,0,1)
    candidate=(r<130)&(b-r>6)&(b-g>5)
    _,components=cv2.connectedComponents(candidate.astype(np.uint8),connectivity=8)
    roots=np.unique(components[:18])
    hard=np.isin(components,roots[roots>0])
    alpha=np.zeros(frame.shape[:2],dtype=np.float32)
    alpha[72:176,236:411]=cv2.GaussianBlur(hard.astype(np.float32),(0,0),.50)
    return alpha


def skin_tone(rgb,xy):
    x,y=(int(v) for v in xy)
    tile=rgb[max(0,y-10):y+12,max(0,x-15):x+16].astype(float)
    r,g,b=tile.transpose(2,0,1)
    pixels=tile[(r>198)&(r-g>12)&(r-b>20)]
    return np.median(pixels,axis=0) if len(pixels) else np.array([244,207,195])


def transfer(base,source,angle):
    canvas=base.astype(np.float32)
    dst_hair=directional_hair(base)
    src_hair=directional_hair(source)
    pairs=(reference_point(angle,0),reference_point(angle,1))
    source_centers=(REFERENCE[0],REFERENCE[1])
    tone=skin_tone(base,reference_point(angle,3))-skin_tone(source,REFERENCE[3])

    # Preserve the original direction's foreshortening at the far eye.
    far=abs(angle)/16
    dimensions=((1-.40*far,1+.10*far) if angle<0 else
                (1+.06*far,1-.41*far))
    packets=[(point,origin,(22*dx,19),dx,1-.10*far,(0,-5))
             for point,origin,dx in zip(pairs,source_centers,dimensions,strict=True)]
    packets.append((reference_point(angle,3),REFERENCE[3],(17*(1-.16*far),12),1-.16*far,1,(0,0)))

    for target,origin,radius,sx,sy,(offx,offy) in packets:
        tx,ty=target[0]+offx,target[1]+offy
        ox,oy=origin[0]+offx,origin[1]+offy
        x0,x1=int(tx-radius[0]-2),int(tx+radius[0]+3)
        y0,y1=int(ty-radius[1]-2),int(ty+radius[1]+3)
        yy,xx=np.indices((y1-y0,x1-x0),dtype=np.float32)
        ex,ey=xx+x0-tx,yy+y0-ty
        coords=np.dstack((ox+ex/sx,oy+ey/sy)).astype(np.float32)
        patch=cv2.remap(source,coords,None,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        hair=cv2.remap(src_hair,coords,None,cv2.INTER_LINEAR)
        mask=smooth((1-np.hypot(ex/radius[0],ey/radius[1]))/.31)
        mask*=1-np.maximum(hair,dst_hair[y0:y1,x0:x1])
        # Keep the copied eye and lip linework. Adapt the skin color around it.
        weight=np.clip((patch[...,0].astype(float)-120)/90,0,1)[...,None]
        corrected=np.clip(patch.astype(float)+tone*weight,0,255)
        canvas[y0:y1,x0:x1]=canvas[y0:y1,x0:x1]*(1-mask[...,None])+corrected*mask[...,None]
    return np.rint(canvas).astype(np.uint8)


def main():
    ART_DIR.mkdir(exist_ok=True)
    front_sources=[np.asarray(face_art(name)) for name in EXPRESSIONS]
    meta=[]
    for i,(angle,stem) in enumerate(zip(ANGLES,STEMS,strict=True)):
        plate=apply_registration(audit.aligned_reference(stem),angle)
        for j,name in enumerate(EXPRESSIONS):
            # Existing frontal expression art supplies the facial paint only.
            # The neck, collar, bow, hair silhouette and torso are common to
            # all four expressions at the same angle.
            pixels=plate if j==0 else transfer(plate,front_sources[j],angle)
            image=Image.fromarray(pixels).crop(BOX)
            file=f"{stem}-{name}.png"
            image.save(ART_DIR/file,optimize=True)
        knot,collar=clothing_offsets(angle)
        meta.append({"angle_x":angle,"source_stem":stem,"knot_shift_xy":knot.tolist(),
                     "collar_shift_xy":collar.tolist(),
                     "registered_landmarks":[list(reference_point(angle,j)) for j in range(6)]})
    tracking.dump(ART_DIR/"registration.json",{
        "coordinate_canvas":[640,960],"image_crop_xyxy":list(BOX),
        "method":"Fix the bow knot, then align the base of the collar V with a local vertical blend.",
        "expression_method":"Transfer the frontal expression artwork to the eyes, brows and mouth; protect the direction's hair from the patch.",
        "expressions":list(EXPRESSIONS),"directions":meta})


if __name__=="__main__":
    main()
