"""Move the greeting forearm in the full-body canvas, with the wrist fixed."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v119/source"))
from prepare_v119 import ARTS,SCALE,copy_inputs,ease,ramp,rgb,skin,write_json

BOX=(180,242,304,410)
L,T,R,B=BOX
X,Y=np.meshgrid(np.arange(L,R,dtype=np.float32),np.arange(T,B,dtype=np.float32))
ANCHOR=66
MOTION_START=15
# In the original full-body view the cuff seam is lower than v119's,
# with a smaller downward displacement at the elbow. Leave the
# portion of the cuff immediately touching the wrist in place.
VERTICAL_PROFILE=((298,0),(307,3),(318,7),(330,8),(349,6.4),(366,4.8),(378,2.1),(389,0))
TARGET_REFERENCE=ARTS[ANCHOR]


def anchor_flow():
    outer=248+22*ramp((Y-316)/32)
    area=ramp((X-192)/12)*ramp((outer-X)/10)
    points,amounts=zip(*VERTICAL_PROFILE,strict=True)
    lower=np.interp(Y,points,amounts).astype(np.float32)*area*.86
    right=.4*area*ramp((Y-301)/14)*(1-ramp((Y-337)/20))
    return np.dstack((right,lower)).astype(np.float32)


def track(from_frame,to_frame):
    one,two=[cv2.cvtColor(im,cv2.COLOR_RGB2GRAY) for im in (from_frame,to_frame)]
    flow=cv2.calcOpticalFlowFarneback(one,two,None,.54,3,17,4,5,1.12,0)
    return X-L+flow[...,0],Y-T+flow[...,1]


def sleeve_field(current,anchor,base,f):
    amount=ease((f-61)/5)*ease((68-f)/2)
    u,v=track(current,anchor)
    flow=cv2.remap(base,u,v,cv2.INTER_LINEAR)*amount
    hand=cv2.dilate(np.uint8(skin(current)),np.ones((9,9),np.uint8))
    flow*=((1-hand)*ramp((Y-298)/5))[...,None]
    return flow


def apply(path,x,y,field):
    with Image.open(path) as img:
        old=np.asarray(img.convert("RGBA"))
    yy,xx=np.mgrid[:old.shape[0],:old.shape[1]].astype(np.float32)
    u,v=(xx+x)*SCALE+20-L,(yy+y)*SCALE-T
    offsets=cv2.remap(field,u,v,cv2.INTER_LINEAR)/SCALE
    working=old.astype(np.float32)/255
    working[...,:3]*=working[...,3:4]
    corrected=cv2.remap(working,xx-offsets[...,0],yy-offsets[...,1],cv2.INTER_LINEAR)
    corrected[...,:3]/=np.maximum(corrected[...,3:4],1e-6)
    corrected=np.uint8(np.clip(corrected,0,1)*255+.5)
    unchanged=np.max(np.abs(offsets),axis=2)<.01
    corrected[unchanged]=old[unchanged]
    Image.fromarray(corrected).save(path,optimize=True)


def prepare(base,work,out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    frames=np.memmap(base/"compare/continuity-v119.rgb",dtype=np.uint8,mode="r").reshape(-1,960,640,3)
    parameters=np.loadtxt(base/"compare/continuity-v119.csv",delimiter=",")
    by_selector={int(round(parameters[f,0])):f for f in range(62,68)}
    anchor=frames[ANCHOR,T:B,L:R]
    flow=anchor_flow()
    info=[]
    for name,x,y,order,*keys in csv.reader((base/"sprites.csv").read_text(encoding="utf-8").splitlines()):
        if not name.startswith("WaveJoined") or order!="100" or len(keys)!=1:
            continue
        selector=int(keys[0])
        if selector not in by_selector:
            continue
        f=by_selector[selector]
        correction=sleeve_field(frames[f,T:B,L:R],anchor,flow,f)
        apply(work/f"{name}.png",int(x),int(y),correction)
        info.append({"frame":f,"motion_s":(f-MOTION_START)/30,"selector":selector,
                     "max_sleeve_shift_px":round(float(correction[...,1].max()),3)})
    source=work/"TrackingModel.java"
    source.write_text(source.read_text(encoding="utf-8").replace("tracking-v119","tracking-v120").replace("追従 v119","追従 v120"),encoding="utf-8")
    write_json(out/"preview/edits.json",{"reference":TARGET_REFERENCE.relative_to(DEV).as_posix(),
        "reference_translation_px":[0,0],"sleeve_vertical_profile_px":VERTICAL_PROFILE,"changed_cels":info})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out"):
        parser.add_argument(name,type=Path)
    prepare(**vars(parser.parse_args()))
