"""Refit the last semitransparent texel on the lower edge of the little finger."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v159/source"))
from prepare_v159 import POSES, REFERENCE, SCALE, copy_inputs, write_json

# Adjacent exposures receive a tapered correction where their pose agrees
# with the registered reference. The exact key has the strongest correction.
STRENGTH={92:.45,93:1.,94:.53}


def refit_edge(cel,reference_alpha,left,top,pose):
    yy,xx=np.indices(cel.shape[:2],dtype=np.float32)
    x=(xx+left)*SCALE+20
    y=(yy+top)*SCALE
    _,dx,dy=POSES[pose]
    target=cv2.remap(reference_alpha,x-dx,y-dy,cv2.INTER_LINEAR)
    alpha=cel[...,3].astype(np.float32)/255
    strength=STRENGTH[pose]
    warm=cel[...,0].astype(np.float32)-cel[...,2]
    # Pick the outermost warm texel in each row, so nothing inside the digit
    # or beyond the selected lower contour is retouched.
    selected=(x>=190.5+dx)&(x<198.8+dx)&(y>=361.65+dy)&(y<366.4+dy)
    selected&=(alpha>=.035)&(warm>8)
    edge=np.max(np.where(selected,xx,-1),axis=1,keepdims=True)
    allowed=selected&(xx==edge)&(target<.66)
    if pose!=93:
        allowed&=alpha<.61
    # Limit antialias coverage at the exterior. Any texel with less coverage
    # than this bound is carried through from the original cel.
    ceiling=np.clip(.53*target+.012,0,1)
    revised=cel.copy()
    revised[...,3]=np.rint(255*(alpha-allowed*strength*np.maximum(alpha-ceiling,0))).astype(np.uint8)
    return revised


def main(base,work,out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    with Image.open(REFERENCE) as image:
        alpha=np.asarray(image.getchannel("A"),dtype=np.float32)/255
    with (base/"sprites.csv").open(encoding="ascii",newline="") as stream:
        origins={name:(int(x),int(y)) for name,x,y,*_ in csv.reader(stream)}
    edits=[]
    for pose,strength in STRENGTH.items():
        name=f"ExplainJoined47_{pose:03}"
        path=work/f"{name}.png"
        with Image.open(path) as image:
            cel=np.array(image.convert("RGBA"))
        result=refit_edge(cel,alpha,*origins[name],pose)
        assert np.array_equal(result[...,:3],cel[...,:3])
        changed=int(np.count_nonzero(result[...,3]!=cel[...,3]))
        if changed:
            Image.fromarray(result).save(path,optimize=True)
            edits.append({"motion_frame":pose-68,"sprite":name,"strength":strength,"changed_texels":changed})
    assert any(entry["motion_frame"]==25 for entry in edits)
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v159","tracking-v160")
                    .replace("追従 v159","追従 v160"),encoding="utf-8")
    preview=out/"preview"
    preview.mkdir(parents=True,exist_ok=True)
    write_json(preview/"edits.json",{"reference":REFERENCE.name,"edits":edits})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out"):
        parser.add_argument(name,type=Path)
    main(**vars(parser.parse_args()))
