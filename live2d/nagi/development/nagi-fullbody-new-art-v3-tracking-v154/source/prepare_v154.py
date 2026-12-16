"""Follow the Explain 02 strand gaps with a continuous local texture warp."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v153/source"))
from prepare_v153 import ART, SCALE, WEIGHTS as SHADE_POSES, copy_inputs, dark_hair, ease, write_json

# Separate left and middle locks at the reference pose; keep the hair beside
# the skirt anchored. Positions are on the fixed 640 × 960 comparison canvas.
POSITION=(193,207,219,233,247,263,273)
SHIFT_X=(0,9,10,7,2,0,0)
ROWS=(357,363,372,386,403,415,430)
ROW_WEIGHT=(0,.36,.86,1.,1.,.74,0)
WEIGHTS={90:.10,91:.26,92:.61,93:1.,94:.77,95:.52,96:.29,97:.11}


def move_locks(source,left,top,strength):
    y,x=np.indices(source.shape[:2],dtype=np.float32)
    u=(x+left)*SCALE+20
    v=(y+top)*SCALE
    # Inverse displacement maps each destination pixel to one source pixel.
    # This keeps the original connected strands and their shading together.
    falloff=np.interp(v[:,0],ROWS,ROW_WEIGHT)[:,None]
    dx=np.interp(u[0],POSITION,SHIFT_X)[None,:]*falloff*strength
    inside=ease((u-227)/7)*ease((251-u)/12)
    lower=ease((v-376)/15)*ease((427-v)/15)
    dy=inside*lower*4.3*strength

    # Below the cuff, protect light sleeve and skin pixels in the upper rows.
    warm_fabric=ease((source[...,0].astype(np.float32)-126)/60)
    opaque=ease((source[...,3].astype(np.float32)-185)/65)
    protect=1-warm_fabric*opaque*(1-ease((v-367)/14))
    dx=(dx*protect).astype(np.float32)
    dy=(dy*protect).astype(np.float32)
    working=source.astype(np.float32)/255
    working[...,:3]*=working[...,3:4]
    revised=cv2.remap(working,x-dx/SCALE,y-dy/SCALE,cv2.INTER_LINEAR)
    revised[...,:3]/=np.maximum(revised[...,3:4],1e-6)
    rgba=np.rint(np.clip(revised,0,1)*255).astype(np.uint8)
    return np.where(((dx>0)|(dy>0))[...,None],rgba,source)



def restore_shading(source, reference, left, top, strength):
    y,x=np.indices(source.shape[:2],dtype=np.float32)
    u,v=(x+left)*SCALE+20,(y+top)*SCALE
    art=cv2.remap(reference,u,v,cv2.INTER_LINEAR)
    color=source[...,:3].astype(np.float32)
    # Refit the color inside the displaced locks, aligned to the reference.
    # The expanded mask still excludes light material and transparent samples.
    common=dark_hair(color,source[...,3]/255)&dark_hair(art[...,:3],art[...,3]/255)
    dist=cv2.distanceTransform(common.astype(np.uint8),cv2.DIST_L2,5)*SCALE
    area=ease((u-214)/8)*ease((267-u)/11)*ease((v-363)/9)*ease((430-v)/11)
    weight=area*ease((dist-.2)/1.2)*min(.86,strength*1.06)
    revised=source.copy()
    revised[...,:3]=np.rint(np.clip(color+np.clip(art[...,:3]-color,-54,54)*weight[...,None],0,255)).astype(np.uint8)
    return revised


def main(base,work,out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    with Image.open(ART) as image:
        canvas=Image.new("RGBA",(640,960))
        canvas.paste(image.convert("RGBA").resize((600,960),Image.Resampling.LANCZOS),(20,0))
    reference=np.array(canvas,dtype=np.float32)
    with (base/"sprites.csv").open(encoding="ascii",newline="") as stream:
        sprites={name:(int(x),int(y)) for name,x,y,*_ in csv.reader(stream)}
    edits=[]
    for pose,strength in WEIGHTS.items():
        name=f"ExplainJoined47_{pose:03}"
        path=work/f"{name}.png"
        with Image.open(path) as image:
            source=np.array(image.convert("RGBA"))
        result=move_locks(source,*sprites[name],strength)
        if pose in SHADE_POSES:
            result=restore_shading(result,reference,*sprites[name],strength)
        changed=int(np.any(result!=source,axis=2).sum())
        assert changed,pose
        Image.fromarray(result).save(path,optimize=True)
        edits.append({"motion_frame":pose-68,"sprite":name,"amount":strength,"changed_texels":changed})
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v153","tracking-v154")
                    .replace("追従 v153","追従 v154"),encoding="utf-8")
    preview=out/"preview"
    preview.mkdir(parents=True,exist_ok=True)
    write_json(preview/"edits.json",{"displacement_x_px":SHIFT_X,"position_x_px":POSITION,
                "row_y_px":ROWS,"row_multiplier":ROW_WEIGHT,"edits":edits})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out"):
        parser.add_argument(name,type=Path)
    main(**vars(parser.parse_args()))
