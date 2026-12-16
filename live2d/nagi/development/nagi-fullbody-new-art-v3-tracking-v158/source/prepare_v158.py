"""Clean the old hand trace and fit the free hair tips to the registered F025 art."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v157/source"))
from prepare_v157 import POSES, SCALE, copy_inputs, ease, premultiply, write_json

REFERENCE=DEV/"nagi-fullbody-new-art-v3-tracking-v157/preview/explain-0833-registered.png"
WEIGHT={91:.31,92:.81,93:1.,94:.86,95:.51,96:.24}


def signed_distance(alpha):
    solid=(alpha>.5).astype(np.uint8)
    return cv2.distanceTransform(solid,cv2.DIST_L2,5)-cv2.distanceTransform(1-solid,cv2.DIST_L2,5)


def adjust(cel,art,left,top,pose):
    iy,ix=np.indices(cel.shape[:2],dtype=np.float32)
    x=(ix+left)*SCALE+20
    y=(iy+top)*SCALE
    strength=WEIGHT[pose]
    _,dx,dy=POSES[pose]
    target=cv2.remap(art,x-dx,y-dy,cv2.INTER_LINEAR)
    cur=premultiply(cel)
    ca,ta=cur[...,3],target[...,3]

    # Remove the remains of the previous hand pose in background pixels.
    # The reference silhouette and the dense part of the current hand are protected.
    to_ref=cv2.distanceTransform((ta<.23).astype(np.uint8),cv2.DIST_L2,5)*SCALE
    under=ease((x-177)/11)*ease((214-x)/5)*ease((y-358)/4)*ease((376-y)/5)
    removal=under*ease((to_ref-1.25)/1.9)*(1-ease((ca-.66)/.19))*strength
    # A dense warm fragment also remains beside the roots of the hair.
    # Remove only the warm pixels where the corresponding drawing is blank.
    warm=cel[...,0].astype(np.float32)-cel[...,2]
    fragment=ease((x-205)/3)*ease((217-x)/2)*ease((y-361)/3)*ease((373-y)/3)
    fragment*=ease((warm-3)/5)*ease((.22-ta)/.16)*strength
    removal=np.maximum(removal,fragment)
    cur*=1-removal[...,None]

    # Align the lower ends only. Keep the sleeve and the upper hair overlap untouched.
    hair=ease((x-221)/11)*ease((270-x)/8)*ease((y-391)/12)*ease((439-y)/9)
    amount=hair*strength
    mixed=cur*(1-amount[...,None])+target*amount[...,None]
    # Preserve a single contour in the blend, including where the tip meets the skirt.
    direction=signed_distance(cur[...,3])*(1-amount)+signed_distance(ta)*amount
    contour=np.clip(.5+direction*.65,0,1)
    alpha=mixed[...,3]+(contour-mixed[...,3])*ease((amount-.15)/.5)*.87
    color=mixed[...,:3]/np.maximum(mixed[...,3:4],1e-6)
    result=np.rint(np.clip(np.dstack((color,alpha)),0,1)*255).astype(np.uint8)
    return np.where(((amount>0)|(removal>0))[...,None],result,cel)


def main(base,work,out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    with Image.open(REFERENCE) as image:
        art=premultiply(np.array(image.convert("RGBA")))
    with (base/"sprites.csv").open(encoding="ascii",newline="") as stream:
        origins={name:(int(x),int(y)) for name,x,y,*_ in csv.reader(stream)}
    edits=[]
    for pose,strength in WEIGHT.items():
        name=f"ExplainJoined47_{pose:03}"
        path=work/f"{name}.png"
        with Image.open(path) as image:
            cel=np.array(image.convert("RGBA"))
        result=adjust(cel,art,*origins[name],pose)
        changed=int(np.any(result!=cel,axis=2).sum())
        assert changed,pose
        Image.fromarray(result).save(path,optimize=True)
        edits.append({"motion_frame":pose-68,"sprite":name,"strength":strength,"changed_texels":changed})
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v157","tracking-v158")
                    .replace("追従 v157","追従 v158"),encoding="utf-8")
    preview=out/"preview"
    preview.mkdir(parents=True,exist_ok=True)
    write_json(preview/"edits.json",{"reference":REFERENCE.name,"edits":edits})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out"):
        parser.add_argument(name,type=Path)
    main(**vars(parser.parse_args()))
