"""Clear the faint underside trace without editing the existing finger and hair pieces."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v158/source"))
from prepare_v158 import POSES, REFERENCE, SCALE, copy_inputs, ease, write_json

# Trace bounds in the fixed render canvas. Skin inside the reference pose and
# the left side of the little finger are protected separately below.
# Each tuple is left, top, right, bottom, strength, and alpha above which the
# patch should preserve the base cel. F024 has a dense but detached old edge.
TRACES={
    92:(196.0,362.,209.,374.,.99,1.0),
    93:(190.0,361.,201.,373.,1.0,.66),
    94:(190.0,360.,200.,373.,.94,.70),
    95:(190.0,361.,202.,372.,.84,.64),
}


def remove_trace(cel,reference_alpha,left,top,pose):
    l,t,r,b,strength,protect_alpha=TRACES[pose]
    yy,xx=np.indices(cel.shape[:2],dtype=np.float32)
    x=(xx+left)*SCALE+20
    y=(yy+top)*SCALE
    _,dx,dy=POSES[pose]
    reference=cv2.remap(reference_alpha,x-dx,y-dy,cv2.INTER_LINEAR)
    distance=cv2.distanceTransform((reference<.20).astype(np.uint8),cv2.DIST_L2,5)*SCALE
    strength_window=ease((x-l)/2)*ease((r-x)/3)*ease((y-t)/2.0)*ease((b-y)/3.5)
    warm=cel[...,0].astype(np.float32)-cel[...,2]
    alpha=cel[...,3].astype(np.float32)/255
    skin_color=ease((warm-5)/10)
    protected=1-ease((alpha-protect_alpha)/.18)
    remove=strength*strength_window*skin_color*protected*ease((distance-.7)/1.35)
    if pose==93:
        # At the authored key, the exact registration identifies a small
        # transparent gap just below the little finger.
        edge=np.interp(y[:,0],[361.5,363,365,367,369,371],[197.5,195.2,193.1,191.0,190.7,191.2])[:,None]
        blank=cv2.remap(reference_alpha,x,y,cv2.INTER_NEAREST)<.07
        gap=(x>edge)&(x<=200)&(y>=361.5)&(y<=371)
        remove=np.maximum(remove,gap*blank*(alpha<.66)*ease((warm-2)/4))
    revised=cel.copy()
    revised[...,3]=np.rint(cel[...,3]*(1-remove)).astype(np.uint8)
    return revised


def main(base,work,out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    with Image.open(REFERENCE) as image:
        alpha=np.asarray(image.getchannel("A"),dtype=np.float32)/255
    with (base/"sprites.csv").open(encoding="ascii",newline="") as stream:
        origins={name:(int(x),int(y)) for name,x,y,*_ in csv.reader(stream)}
    rows=[]
    for pose,params in TRACES.items():
        name=f"ExplainJoined47_{pose:03}"
        path=work/f"{name}.png"
        with Image.open(path) as image:
            cel=np.array(image.convert("RGBA"))
        result=remove_trace(cel,alpha,*origins[name],pose)
        assert np.array_equal(cel[...,:3],result[...,:3])
        changed=int(np.count_nonzero(cel[...,3]!=result[...,3]))
        assert changed,pose
        Image.fromarray(result).save(path,optimize=True)
        rows.append({"motion_frame":pose-68,"sprite":name,"trace_box_px":params[:4],"changed_texels":changed})
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v158","tracking-v159")
                    .replace("追従 v158","追従 v159"),encoding="utf-8")
    preview=out/"preview"
    preview.mkdir(parents=True,exist_ok=True)
    write_json(preview/"edits.json",{"reference":REFERENCE.name,"edits":rows})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out"):
        parser.add_argument(name,type=Path)
    main(**vars(parser.parse_args()))
