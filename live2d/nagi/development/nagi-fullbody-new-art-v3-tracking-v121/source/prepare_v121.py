"""Redraw the cuff seam and fit the elbow edge to the full-body reference."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v119/source"))
from prepare_v119 import (ARTS,BG,BOX,X,Y,cloth,composite,copy_inputs,ease,ramp,rgb,
                          skin,track,window,write_json)

L,T,R,B=BOX
ANCHOR=66
SEAM_GUIDE=((207,312),(213,321),(220,326),(229,324),(235,320),(239,312))
ELBOW_BOX=(208,334,272,379)


def edge_band(mask):
    mask=np.uint8(mask)
    a=cv2.distanceTransform(mask,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
    b=cv2.distanceTransform(1-mask,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
    return 1-ramp((np.abs(a-b)-2)/7)


def region(base,art):
    # Cover the full old seam and its intended replacement, so that
    # the darker contour can travel as one line.
    seam=np.zeros(X.shape,np.uint8)
    path=np.int32(SEAM_GUIDE)-np.int32((L,T))
    cv2.polylines(seam,[path],False,1,12,cv2.LINE_AA)
    seam=cv2.GaussianBlur(seam.astype(np.float32),(0,0),2.0)
    seam*=window(199,304,251,339,6)*.92

    # The elbow outline borders both the sky and dark rear hair. Use
    # that local color boundary to locate the sleeve on both drawings.
    band=np.maximum(edge_band(cloth(art)),edge_band(cloth(base)))
    elbow=band*window(*ELBOW_BOX,9)*.87
    area=np.maximum(seam,elbow)
    hand=cv2.dilate(np.uint8(skin(base)|skin(art)),np.ones((9,9),np.uint8))
    return area*(1-hand)*ramp((Y-301)/5)


def make_patch(base,art):
    ref=art.astype(np.float32)
    old=base.astype(np.float32)
    weight=region(base,art)
    common=cv2.erode(np.uint8(cloth(base)&cloth(art)),np.ones((3,3),np.uint8)).astype(bool)
    common&=weight>.15
    offset=np.median(old[common]-ref[common],axis=0).clip(-9,9) if np.any(common) else np.zeros(3,np.float32)
    # Keep the existing local garment tone while replacing the line.
    tint=cv2.GaussianBlur(cloth(art).astype(np.float32),(0,0),1.2)
    foreground=ramp((np.abs(ref-BG).max(axis=2)-7)/25)
    premult=np.clip(ref-BG*(1-foreground[...,None])+offset*tint[...,None]*foreground[...,None],0,255)
    premult=np.minimum(premult,255*foreground[...,None])/255
    return np.dstack((premult*weight[...,None],foreground*weight,weight))


def mapped_patch(current,reference,patch,f):
    strength=ease((f-62)/4)*ease((69-f)/3)
    u,v=track(current,reference)
    result=cv2.remap(patch,u,v,cv2.INTER_LINEAR)*strength
    protected=cv2.dilate(np.uint8(skin(current)),np.ones((9,9),np.uint8)).astype(bool)
    result[protected|(Y<=300)]=0
    return result


def prepare(base,work,out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    frames=np.memmap(base/"compare/continuity-v120.rgb",dtype=np.uint8,mode="r").reshape(-1,960,640,3)
    parameters=np.loadtxt(base/"compare/continuity-v120.csv",delimiter=",")
    origin=frames[ANCHOR,T:B,L:R]
    art=rgb(ARTS[ANCHOR])[T:B,L:R]
    correction=make_patch(origin,art)
    selectors={int(round(parameters[f,0])):f for f in range(63,69)}
    edits=[]
    for name,x,y,order,*ids in csv.reader((base/"sprites.csv").read_text(encoding="utf-8").splitlines()):
        if not name.startswith("WaveJoined") or order!="100" or len(ids)!=1:
            continue
        selector=int(ids[0])
        if selector in selectors:
            f=selectors[selector]
            composite(work/f"{name}.png",int(x),int(y),mapped_patch(frames[f,T:B,L:R],origin,correction,f))
            edits.append({"frame":f,"motion_s":(f-15)/30,"selector":selector})
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v120","tracking-v121").replace("追従 v120","追従 v121"),encoding="utf-8")
    write_json(out/"preview/edits.json",{"reference":ARTS[ANCHOR].relative_to(DEV).as_posix(),
        "reference_translation_px":[0,0],"cuff_seam_path":SEAM_GUIDE,"elbow_box":ELBOW_BOX,"changed_cels":edits})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ("base","work","out"):
        parser.add_argument(field,type=Path)
    prepare(**vars(parser.parse_args()))
