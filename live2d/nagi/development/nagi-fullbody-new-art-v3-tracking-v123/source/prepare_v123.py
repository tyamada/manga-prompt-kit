"""Match the greeting cuff seam contrast without moving the sleeve or hand."""
import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v122/source"))
from prepare_v122 import (ANCHOR,ARTS,BG,L,T,R,B,X,Y,SEAM_GUIDE,copy_inputs,ease,ramp,
                          rgb,skin,stroke,track,window,write_json)
from prepare_v119 import SCALE


def dark_detail(im):
    gray=cv2.cvtColor(im.astype(np.float32),cv2.COLOR_RGB2GRAY)
    return cv2.GaussianBlur(gray,(0,0),2)-gray


def tone_field(base,art):
    desired,current=map(dark_detail,(art,base))
    guide=stroke(SEAM_GUIDE,6,1)
    samples=(guide>.56)&(desired>7)&(Y>=311)&(X>=209)&(X<239)
    support=guide*window(201,306,247,334,4)
    foreground=ramp((np.max(np.abs(base.astype(np.float32)-BG),axis=2)-12)/10)
    positive=np.clip(desired,0,50)*support*foreground
    # Estimate attenuation from the two texture samples, then solve for
    # the measured difference between the line and adjacent garment.
    spread=cv2.GaussianBlur(positive,(0,0),.84)
    response=(spread-cv2.GaussianBlur(spread,(0,0),2))[samples].mean()
    wanted=float(np.mean((desired-current)[samples]))
    gain=float(np.clip(wanted/max(float(response),.1),0,.93))
    return positive*gain,{"art_contrast":round(float(desired[samples].mean()),4),
        "base_contrast":round(float(current[samples].mean()),4),
        "gain":round(gain,4),"sample_pixels":int(samples.sum())}


def frame_tone(current,anchor,reference,f):
    x,y=track(current,anchor)
    strength=ease((f-62)/4)*ease((69-f)/3)
    tone=cv2.remap(reference,x,y,cv2.INTER_LINEAR)*strength
    protected=cv2.dilate(np.uint8(skin(current)),np.ones((9,9),np.uint8))
    tone*=ramp((Y-304)/4)*ramp((336-Y)/3)*(1-protected)
    foreground=ramp((np.max(np.abs(current.astype(np.float32)-BG),axis=2)-15)/9)
    return tone*foreground


def paint(path,x,y,tone):
    with Image.open(path) as image:
        pixels=np.array(image.convert("RGBA"))
    yy,xx=np.mgrid[:pixels.shape[0],:pixels.shape[1]].astype(np.float32)
    u,v=(xx+x)*SCALE+20-L,(yy+y)*SCALE-T
    adjustment=cv2.remap(tone,u,v,cv2.INTER_LINEAR)
    # Keep the original alpha, hand/cuff border and mesh positions.
    adjustment*=ramp((pixels[...,3].astype(np.float32)-228)/24)
    colors=np.clip(pixels[...,:3].astype(np.float32)-adjustment[...,None],0,255)
    pixels[...,:3]=np.uint8(colors+.5)
    Image.fromarray(pixels).save(path,optimize=True)


def prepare(base,work,out):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    frames=np.memmap(base/"compare/continuity-v122.rgb",dtype=np.uint8,mode="r").reshape(-1,960,640,3)
    input_rows=np.loadtxt(base/"compare/continuity-v122.csv",delimiter=",")
    anchor=frames[ANCHOR,T:B,L:R]
    art=rgb(ARTS[ANCHOR])[T:B,L:R]
    tone,calibration=tone_field(anchor,art)
    selectors={int(round(input_rows[f,0])):f for f in range(63,69)}
    edits=[]
    for name,x,y,order,*ids in csv.reader((base/"sprites.csv").read_text(encoding="utf-8").splitlines()):
        if not name.startswith("WaveJoined") or order!="100" or len(ids)!=1:
            continue
        selector=int(ids[0])
        if selector not in selectors:
            continue
        f=selectors[selector]
        color=frame_tone(frames[f,T:B,L:R],anchor,tone,f)
        paint(work/f"{name}.png",int(x),int(y),color)
        edits.append({"frame":f,"motion_s":(f-15)/30,"selector":selector})
    java=work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v122","tracking-v123").replace("追従 v122","追従 v123"),encoding="utf-8")
    write_json(out/"preview/edits.json",{"reference":ARTS[ANCHOR].relative_to(DEV).as_posix(),
        "reference_translation_px":[0,0],"seam_path":SEAM_GUIDE,"calibration":calibration,
        "alpha_unchanged":True,"changed_cels":edits})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","out"):
        parser.add_argument(name,type=Path)
    prepare(**vars(parser.parse_args()))
