"""Finish the greeting cuff ink and outer elbow edge on the full-body canvas."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v121/source"))
from prepare_v121 import ANCHOR,ARTS,BG,L,T,R,B,X,Y,SEAM_GUIDE
from prepare_v121 import cloth,composite,copy_inputs,ease,ramp,rgb,skin,track,window,write_json

# Follow only the outside of the sleeve; keep the rest of the rear-hair
# texture and the interior elbow folds in the v121 cel.
ELBOW_GUIDE=((215,337),(218,347),(224,356),(230,362),(239,367),
             (246,364),(254,357),(261,346),(265,336))
SEAM_WINDOW=(202,306,246,335)


def stroke(path,radius,sigma):
    mask=np.zeros(X.shape,np.uint8)
    local=np.int32(path)-np.int32((L,T))
    cv2.polylines(mask,[local],False,255,radius,cv2.LINE_AA)
    return cv2.GaussianBlur(mask.astype(np.float32)/255,(0,0),sigma)


def make_patch(model,art):
    old=model.astype(np.float32)
    original=art.astype(np.float32)
    seam=stroke(SEAM_GUIDE,8,1.2)*window(*SEAM_WINDOW,5)
    elbow=stroke(ELBOW_GUIDE,10,1.6)*window(207,330,273,376,6)
    protected=cv2.dilate(np.uint8(skin(model)|skin(art)),np.ones((9,9),np.uint8))
    safe=(1-protected)*ramp((Y-302)/6)
    # Apply the original line with the surrounding cloth tone intact.
    # Low-frequency tone correction has no effect on the line contrast.
    on_cloth=(cloth(model)&cloth(art))&(seam>.04)&(seam<.62)
    offset=np.median(old[on_cloth]-original[on_cloth],axis=0).clip(-6,6) if np.any(on_cloth) else np.zeros(3,np.float32)
    gray=cv2.cvtColor(original,cv2.COLOR_RGB2GRAY)
    ink=np.clip(cv2.GaussianBlur(gray,(0,0),2)-gray,0,52)
    # Recover fine ink softened by rasterization of the model texture.
    # Apply only the dark line component within the seam, not the fabric.
    ink_compensation=np.minimum(ink*.64,29)*seam
    rgb_color=np.clip(original+offset*seam[...,None]-ink_compensation[...,None],0,255)
    weight=np.maximum(seam*.98,elbow*.91)*safe
    donor_alpha=ramp((np.abs(original-BG).max(axis=2)-6)/25)
    premult=np.clip(rgb_color-BG*(1-donor_alpha[...,None]),0,255)
    premult=np.minimum(premult,255*donor_alpha[...,None])/255
    return np.dstack((premult*weight[...,None],donor_alpha*weight,weight))


def apply_frame(current,anchor,donor,f):
    u,v=track(current,anchor)
    weight=ease((f-62)/4)*ease((69-f)/3)
    correction=cv2.remap(donor,u,v,cv2.INTER_LINEAR)*weight
    protected=cv2.dilate(np.uint8(skin(current)),np.ones((9,9),np.uint8))
    correction[(protected>0)|(Y<=301)]=0
    return correction


def prepare(base,work,out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    frames=np.memmap(base/"compare/continuity-v121.rgb",dtype=np.uint8,mode="r").reshape(-1,960,640,3)
    selector_values=np.loadtxt(base/"compare/continuity-v121.csv",delimiter=",")
    by_selector={int(round(selector_values[f,0])):f for f in range(63,69)}
    anchor=frames[ANCHOR,T:B,L:R]
    donor=make_patch(anchor,rgb(ARTS[ANCHOR])[T:B,L:R])
    changes=[]
    for name,x,y,order,*ids in csv.reader((base/"sprites.csv").read_text(encoding="utf-8").splitlines()):
        if not name.startswith("WaveJoined") or order!="100" or len(ids)!=1:
            continue
        selector=int(ids[0])
        if selector not in by_selector:
            continue
        f=by_selector[selector]
        field=apply_frame(frames[f,T:B,L:R],anchor,donor,f)
        composite(work/f"{name}.png",int(x),int(y),field)
        changes.append({"frame":f,"motion_s":(f-15)/30,"selector":selector})
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v121","tracking-v122").replace("追従 v121","追従 v122"),encoding="utf-8")
    write_json(out/"preview/edits.json",{"reference":ARTS[ANCHOR].relative_to(DEV).as_posix(),
        "reference_translation_px":[0,0],"cuff_seam_path":SEAM_GUIDE,
        "outer_elbow_path":ELBOW_GUIDE,"changed_cels":changes})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("base","work","out"):
        parser.add_argument(arg,type=Path)
    prepare(**vars(parser.parse_args()))
