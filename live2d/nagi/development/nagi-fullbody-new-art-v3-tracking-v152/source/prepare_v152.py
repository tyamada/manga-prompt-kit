"""Fit the visible fingers and rear hair to Explain 02 without moving the cuff."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v151/source"))
from prepare_v151 import SCALE, copy_inputs, ease, premultiply, write_json

ART=DEV/"nagi-fullbody-new-art-v3/art/explain-02.png"
# Frame 25 uses the original position. The adjacent art samples follow the
# existing hand trajectory as it enters and leaves that key pose.
POSES={
    91:(.19,-1.5,4.2),92:(.52,-.5,1.8),93:(.87,0.,0.),
    94:(.62,.4,-.6),95:(.40,-.9,-1.5),96:(.20,-2.,-2.4),97:(.08,-3.,-3.),
}


def silhouette(alpha):
    solid=(alpha>=.5).astype(np.uint8)
    return cv2.distanceTransform(solid,cv2.DIST_L2,5)-cv2.distanceTransform(1-solid,cv2.DIST_L2,5)


def rgb(premultiplied):
    return premultiplied[...,:3] / np.maximum(premultiplied[...,3:4],1e-6)


def tune(cel, art, origin, pose):
    strength,dx,dy=POSES[pose]
    left,top=origin
    # Grid in the original cel coordinates preserves its placement and mesh.
    yy,xx=np.indices(cel.shape[:2],dtype=np.float32)
    x=(xx+left)*SCALE+20
    y=(yy+top)*SCALE
    source=premultiply(cel)
    target=cv2.remap(art,x-dx,y-dy,cv2.INTER_LINEAR)
    original_color=rgb(source)
    # Move the connected hair strands as a painted group. A distance-field
    # mix across gaps can erase whole tips in the adjacent poses.
    hair=ease((x-192)/12)*ease((280-x)/24)*ease((y-355)/23)*ease((434-y)/13)
    sleeve=ease((original_color[...,0]-.44)/.15)*ease((source[...,3]-.55)/.35)
    hair*=1-sleeve*(1-ease((y-380)/14))
    displaced=cv2.remap(source,xx-16*strength*hair/SCALE,yy,cv2.INTER_LINEAR)
    # Fit only the fingers; taper before the existing palm meets the cuff.
    fingers=ease((x-169)/7)*ease((210-x)/12)*ease((y-304)/8)*ease((372-y)/9)
    amount=strength*fingers
    sa,ta=displaced[...,3],target[...,3]
    original_color=rgb(displaced)
    interpolated=silhouette(sa)*(1-amount)+silhouette(ta)*amount
    contour=np.clip(.5+interpolated*.58,0,1)
    # Keep one contour in places where the two drawings disagree on coverage.
    alpha=sa+(contour-sa)*ease(amount/.58)
    close_colors=amount*ta
    incoming=ease((.55-sa)/.40)*ta*ease(amount/.38)
    tint=np.maximum(close_colors,incoming)
    color=original_color+(rgb(target)-original_color)*tint[...,None]
    rgba=np.rint(np.clip(np.dstack((color,alpha)),0,1)*255).astype(np.uint8)
    return np.where(((amount>0)|(hair>0))[...,None],rgba,cel)


def main(base,work,out,artwork):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    with Image.open(artwork) as image:
        scaled=image.convert("RGBA").resize((600,960),Image.Resampling.LANCZOS)
    drawing=Image.new("RGBA",(640,960))
    drawing.paste(scaled,(20,0))
    art=premultiply(np.array(drawing))
    with (base/"sprites.csv").open(encoding="ascii",newline="") as stream:
        sprites={name:(int(x),int(y)) for name,x,y,*_ in csv.reader(stream)}
    edits=[]
    for pose in POSES:
        name=f"ExplainJoined47_{pose:03}"
        path=work/f"{name}.png"
        with Image.open(path) as image:
            cel=np.array(image.convert("RGBA"))
        result=tune(cel,art,sprites[name],pose)
        changed=int(np.any(cel!=result,axis=2).sum())
        assert changed
        Image.fromarray(result).save(path,optimize=True)
        edits.append({"motion_frame":pose-68,"sprite":name,"reference_weight_and_xy":POSES[pose],"changed_texels":changed})
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v151","tracking-v152")
                    .replace("追従 v151","追従 v152"),encoding="utf-8")
    preview=out/"preview"
    preview.mkdir(parents=True,exist_ok=True)
    write_json(preview/"edits.json",{"reference":artwork.name,"edits":edits})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out"):
        parser.add_argument(name,type=Path)
    parser.add_argument("--artwork",type=Path,default=ART)
    main(**vars(parser.parse_args()))
