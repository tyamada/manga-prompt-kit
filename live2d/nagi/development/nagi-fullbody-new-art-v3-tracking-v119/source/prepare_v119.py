"""Restore the greeting sleeve boundary and forearm from wrist-aligned art."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v118/source"))
from prepare_v118 import ARTS,SCALE,copy_inputs,ease,ramp,rgb,write_json

BOX=(171,245,299,403)
L,T,R,B=BOX
X,Y=np.meshgrid(np.arange(L,R,dtype=np.float32),np.arange(T,B,dtype=np.float32))
BG=np.float32((244,245,248))
# Cuff endpoints are registered against the existing hand. The last
# vertex permits a small contour change toward the artwork at the elbow.
FOREARM={
    66:(((211,303),(232,296),(240,366)),((209,296),(229,290),(241,361))),
    68:(((198,300),(220,302),(242,365)),((198,300),(221,303),(242,362))),
}
EARLY = (((229,286),(213,332),(237,355)),((229,286),(215,332),(238,355)))
KEYS=(23,66,68)


def warp(art,points):
    origin=np.float32((L,T))
    a,b=[np.float32(arr)-origin for arr in points]
    matrix=cv2.getAffineTransform(a,b)
    return cv2.warpAffine(art,matrix,(R-L,B-T),flags=cv2.INTER_CUBIC,borderValue=tuple(map(float,BG)))


def cloth(rgb):
    red,green,blue=np.moveaxis(rgb.astype(np.float32),-1,0)
    return (red>154)&(red<235)&(blue-red>4)&(blue-green>2)


def skin(rgb):
    red,green,blue=np.moveaxis(rgb.astype(np.float32),-1,0)
    return (red-green>13)&(red-blue>20)&(red>123)


def window(l,t,r,b,feather):
    return (ramp((X-l)/feather)*ramp((r-X)/feather)
            *ramp((Y-t)/feather)*ramp((b-Y)/feather))


def donor(frame,raw_art,key):
    ref=warp(raw_art,EARLY if key==23 else FOREARM[key]).astype(np.float32)
    old=frame.astype(np.float32)
    if key==23:
        # The narrow inner tuft is baked into the same cel as the sleeve.
        # Rebuild that short cloth/hair boundary from the registered edge.
        area=window(234,282,273,356,11)
        confidence=.84
    else:
        # Include the broad outside lobe of the sleeve at the elbow. The
        # wrist and the near cuff seam are outside the replacement field.
        area=window(191,298,268,375,10)
        confidence=.81
    protect=cv2.dilate(np.uint8(skin(old)|skin(ref)),np.ones((7,7),np.uint8))
    area*=1-cv2.GaussianBlur(protect.astype(np.float32),(0,0),1.1)
    shared=(cv2.GaussianBlur((cloth(old)&cloth(ref)).astype(np.float32),(0,0),1.3)>.72)&(area>.2)
    offset=np.median(old[shared]-ref[shared],axis=0).clip(-14,14) if np.any(shared) else np.zeros(3,np.float32)
    reference_difference=np.abs(ref-BG).max(axis=2)
    donor_alpha=ramp((reference_difference-7)/25)
    cloth_tint=cv2.GaussianBlur(cloth(ref).astype(np.float32),(0,0),1.15)
    # Remove the light background contribution from antialiased edges
    # before mapping the patch to the sprite.
    clean=(ref-BG*(1-donor_alpha[...,None]))/np.maximum(donor_alpha[...,None],.001)
    clean=np.clip(clean+offset*cloth_tint[...,None],0,255)
    return clean*donor_alpha[...,None],donor_alpha,area*confidence


def track(current,source):
    gray=[cv2.cvtColor(im,cv2.COLOR_RGB2GRAY) for im in (current,source)]
    motion=cv2.calcOpticalFlowFarneback(*gray,None,.55,3,17,4,5,1.15,0)
    return X-L+motion[...,0],Y-T+motion[...,1]


def transfer(current,anchor,f):
    if f<35:
        keys=((23,ease((f-19)/4)*ease((28-f)/5)),)
    else:
        strength=ease((f-62)/4)*ease((73-f)/5)
        blend=ease((f-66)/2)
        keys=((66,strength*(1-blend)),(68,strength*blend))
    parts=np.zeros((*X.shape,5),np.float32)
    for key,weight in keys:
        if weight<=0:
            continue
        model,patch=anchor[key]
        mx,my=track(current,model)
        rgb_a,alpha,area=patch
        colored=np.dstack((rgb_a/255*area[...,None],alpha*area,area))
        parts+=cv2.remap(colored,mx,my,cv2.INTER_LINEAR)*weight
    # Freeze the hand and its immediate contour in the current cel, even
    # when the tracked donor differs from the current pose.
    if f>35:
        protected=cv2.dilate(np.uint8(skin(current)),np.ones((9,9),np.uint8)).astype(bool)
        parts[protected]=0
        parts[Y<=298]=0
    return parts


def composite(path,x,y,patch):
    rgba=np.array(Image.open(path).convert("RGBA"),dtype=np.float32)/255
    h,w=rgba.shape[:2]
    yy,xx=np.mgrid[:h,:w].astype(np.float32)
    u=(xx+x)*SCALE+20-L
    v=(yy+y)*SCALE-T
    part=cv2.remap(patch,u,v,cv2.INTER_LINEAR)
    amount=part[...,4:5]
    if not np.any(amount):
        return
    old_alpha=rgba[...,3:4]
    alpha=old_alpha*(1-amount)+part[...,3:4]
    straight=(rgba[...,:3]*old_alpha*(1-amount)+part[...,:3])/np.maximum(alpha,.0001)
    corrected=np.uint8(np.clip(np.dstack((straight,alpha)),0,1)*255+.5)
    preserve=amount[...,0]<=0
    corrected[preserve]=(rgba[preserve]*255+.5).astype(np.uint8)
    Image.fromarray(corrected).save(path,optimize=True)


def prepare(base,work,out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    frames=np.memmap(base/"compare/continuity-v118.rgb",dtype=np.uint8,mode="r").reshape(-1,960,640,3)
    parameters=np.loadtxt(base/"compare/continuity-v118.csv",delimiter=",")
    anchor={}
    for key in KEYS:
        model=frames[key,T:B,L:R]
        art=rgb(ARTS[key])[T:B,L:R]
        anchor[key]=(model,donor(model,art,key))
    frames_for={int(round(parameters[f,0])):f for f in (*range(20,28),*range(63,73))}
    edits=[]
    for name,x,y,order,*ids in csv.reader((base/"sprites.csv").read_text(encoding="utf-8").splitlines()):
        if not name.startswith("WaveJoined") or order!="100" or len(ids)!=1:
            continue
        selector=int(ids[0])
        if selector not in frames_for:
            continue
        f=frames_for[selector]
        patch=transfer(frames[f,T:B,L:R],anchor,f)
        composite(work/f"{name}.png",int(x),int(y),patch)
        edits.append({"frame":f,"selector":selector})
    source=work/"TrackingModel.java"
    source.write_text(source.read_text(encoding="utf-8").replace("tracking-v118","tracking-v119").replace("追従 v118","追従 v119"),encoding="utf-8")
    write_json(out/"preview/edits.json",{"reference_frames":{f:ARTS[f].relative_to(DEV).as_posix() for f in KEYS},
        "early_boundary_alignment":EARLY,"forearm_alignment":FOREARM,"changed_cels":edits})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out"):
        parser.add_argument(name,type=Path)
    prepare(**vars(parser.parse_args()))
