"""Stage the greeting palm turn between the original 02 and 03 drawings."""
import importlib.util
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
V7=ROOT.with_name("nagi-fullbody-new-art-v3-tracking-v7")
spec=importlib.util.spec_from_file_location("wave_v7_builder",V7/"source"/"prepare_v7.py")
v7=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=v7
spec.loader.exec_module(v7)
explain=v7.explain
base=v7.base


def registered_hand(hands,source_wrists,wrist,tip,u):
    length,axis,normal=explain.basis(tip-wrist)
    # Roll toward the edge first, then reveal the open drawing as the
    # palm turns out. The spread of the fingers lags the palm.
    turn_in=float(explain.smooth((u-.12)/.37))
    reveal=float(explain.smooth((u-.16)/.57))
    palm_out=float(explain.smooth((u-.35)/.55))
    finger_out=float(explain.smooth((u-.43)/.54))
    palm_widths=(1-.48*turn_in,.52+.48*palm_out)
    finger_widths=(1-.61*turn_in,.40+.60*finger_out)

    x0=max(0,int(min(wrist[0],tip[0])-74));x1=min(base.W,int(max(wrist[0],tip[0])+74))
    y0=max(0,int(min(wrist[1],tip[1])-74));y1=min(base.H,int(max(wrist[1],tip[1])+74))
    y,x=np.indices((y1-y0,x1-x0),dtype=np.float32)
    offset=np.stack((x+x0-wrist[0],y+y0-wrist[1]),axis=2)
    along=offset@axis
    across=offset@normal
    palm_section=explain.smooth((along-5)/19)
    fingers_section=explain.smooth((along-28)/31)

    distances,colors=[],[]
    for i,(hand,anchor,end) in enumerate(zip(hands,source_wrists,v7.FINGERTIPS,strict=True)):
        n,source_axis,source_normal=explain.basis(end-anchor)
        projected=palm_widths[i]*(1-fingers_section)+finger_widths[i]*fingers_section
        taper=1+(projected-1)*palm_section
        mapping=anchor+(along*n/length)[...,None]*source_axis+(across/taper)[...,None]*source_normal
        mapping=mapping.astype(np.float32)
        distances.append(cv2.remap(hand.distance,mapping,None,cv2.INTER_LINEAR,borderValue=-128))
        colors.append(cv2.remap(hand.pixels,mapping,None,cv2.INTER_LINEAR,borderValue=0))
    first,second=distances
    # Interpolate one silhouette. Locally prefer the drawing that contains
    # the pixel so an ink stroke outside its own finger does not reappear.
    distance=(1-reveal)*first+reveal*second
    favor=explain.smooth((second-first+6)/12)
    ink_weight=np.clip(reveal+(favor-.5)*3.2*reveal*(1-reveal),0,1)[...,None]
    ink=colors[0]*(1-ink_weight)+colors[1]*ink_weight
    alpha=(np.clip(distance*.80+.5,0,1)*255)[...,None]
    canvas=Image.new("RGBA",(base.W,base.H))
    canvas.alpha_composite(Image.fromarray(np.uint8(np.rint(np.concatenate((ink,alpha),axis=2)))),(x0,y0))
    return canvas


def main():
    v7.registered_hand=registered_hand
    v7.main()
    path=Path(sys.argv[2])/"TrackingModel.java"
    code=path.read_text(encoding="utf-8")
    code=code.replace('tracking-v7";','tracking-v8";').replace("表情・追従 v7","表情・追従 v8")
    path.write_text(code,encoding="utf-8")


if __name__=="__main__":
    main()
