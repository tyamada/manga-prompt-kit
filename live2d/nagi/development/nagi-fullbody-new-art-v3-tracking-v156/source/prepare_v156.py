"""Fit rear-hair ink width while preserving the underlying color and alpha."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v155/source"))
from prepare_v155 import SCALE, copy_inputs, ease, navy, write_json

WEIGHT={90:.08,91:.24,92:.55,93:.96,94:.72,95:.43,96:.21,97:.08}
# Approximate render-space centers of the two dark strokes. They move slightly
# toward the right lower in the lock, so the radius follows the curved line.
STROKES=(
    ((361,366,374,382,389,396),(228.8,229.7,230.4,230.6,231.0,231.8),3.15,.60),
    ((361,366,373,379,386),(244.6,245.0,244.0,243.5,244.1),3.0,1.47),
)
# Keep the correction on the corresponding lock as the gesture moves.
SHIFT={90:-2.,91:-1.8,92:-.6,93:0.,94:.25,95:-.85,96:-1.55,97:-2.0}


def detail_pass(source,left,top,pose):
    yy,xx=np.indices(source.shape[:2],dtype=np.float32)
    x=(xx+left)*SCALE+20
    y=(yy+top)*SCALE
    alpha=source[...,3].astype(np.float32)/255
    color=source[...,:3].astype(np.float32)
    hair=navy(color,alpha)
    hair_distance=cv2.distanceTransform(hair.astype(np.uint8),cv2.DIST_L2,5)*SCALE
    mass=cv2.GaussianBlur(hair.astype(np.float32),(0,0),1.42/SCALE,sigmaY=.85/SCALE)
    band=cv2.GaussianBlur(color*hair[...,None],(0,0),1.42/SCALE,sigmaY=.85/SCALE)
    band/=np.maximum(mass[...,None],1e-5)
    detail=np.where(hair[...,None],color-band,0)
    corrected=color.copy()
    for rows,centers,radius,scale in STROKES:
        center=np.interp(y[:,0],rows,centers)[:,None]+SHIFT[pose]
        distance=x-center
        vweight=ease((y-rows[0])/5)*ease((rows[-1]-y)/6)
        support=ease((radius-np.abs(distance))/1.25)*ease((hair_distance-.45)/1.05)
        strength=WEIGHT[pose]*vweight*support
        sampled=cv2.remap(detail,(xx+distance*(scale-1)/SCALE).astype(np.float32),yy,cv2.INTER_LINEAR)
        delta=np.clip(sampled-detail,-26,26)
        # Remove each row's mean correction inside the stroke. This changes
        # the width of the narrow detail without shifting the band's shading.
        total=strength.sum(axis=1,keepdims=True)
        bias=(delta*strength[...,None]).sum(axis=1,keepdims=True)/np.maximum(total[...,None],1e-5)
        corrected+=(delta-bias)*strength[...,None]
    result=source.copy()
    result[...,:3]=np.rint(np.clip(corrected,0,255)).astype(np.uint8)
    return result


def main(base,work,out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    with (base/"sprites.csv").open(encoding="ascii",newline="") as stream:
        origins={name:(int(x),int(y)) for name,x,y,*_ in csv.reader(stream)}
    edits=[]
    for pose,strength in WEIGHT.items():
        name=f"ExplainJoined47_{pose:03}"
        path=work/f"{name}.png"
        with Image.open(path) as image:
            source=np.array(image.convert("RGBA"))
        result=detail_pass(source,*origins[name],pose)
        assert np.array_equal(result[...,3],source[...,3])
        changed=int(np.any(result!=source,axis=2).sum())
        assert changed
        Image.fromarray(result).save(path,optimize=True)
        edits.append({"motion_frame":pose-68,"sprite":name,"amount":strength,"changed_texels":changed})
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v155","tracking-v156")
                    .replace("追従 v155","追従 v156"),encoding="utf-8")
    preview=out/"preview"
    preview.mkdir(parents=True,exist_ok=True)
    write_json(preview/"edits.json",{"reference":"explain-02.png","strokes":STROKES,"edits":edits})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out"):
        parser.add_argument(name,type=Path)
    main(**vars(parser.parse_args()))
