"""Register the rising jaw and lapels to bow 03/04 as one set of strokes."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

V4 = Path(__file__).resolve().parents[2]/"nagi-fullbody-new-art-v3-bow-rig-v4"
sys.path.insert(0,str(V4/"source"))
from refine_bow_entry import (X,Y,X0,Y0,blend,controls,load_pose,
                             premul,remap,smooth,straight,warp_maps)

FRAMES = range(49,56)
JAW = np.array([
    [(288,248),(297,259),(308,267),(318,272),(323,274),
     (332,271),(343,265),(353,257),(360,246)],
    [(287,214),(296,226),(306,234),(316,241),(322,246),
     (332,241),(342,235),(352,226),(359,215)],
],dtype=np.float32)
CLOTHING = np.array([
    [(295,266),(350,265),(308,283),(335,283),(323,286),(296,299),
     (351,299),(322,302),(302,315),(344,315),(311,329),(333,329),
     (242,258),(273,245),(255,251),(395,258),(368,244),(384,250)],
    [(295,237),(350,236),(310,265),(334,265),(322,273),(295,284),
     (353,284),(322,287),(300,301),(346,300),(311,319),(333,319),
     (242,257),(274,242),(255,250),(395,257),(366,241),(385,249)],
],dtype=np.float32)


def registration(pose,jaw,clothing):
    layout=controls(pose,np.concatenate((jaw,clothing)))
    # The detailed jaw replaces the generic chin control.
    return np.delete(layout,26,axis=0)


def recover(art,a,b,layouts,t,strength):
    ma,mb=warp_maps(*layouts,t)
    donor_a,donor_b=remap(premul(a.art),ma),remap(premul(b.art),mb)
    x,y=X+X0,Y+Y0
    jaw=blend(*JAW,t)
    curve=np.interp(x[0],jaw[:,0],jaw[:,1])[None,:]
    lower_eye_a=max(a.boxes[k][3] for k in ("Eye_L","Eye_R"))
    lower_eye_b=max(b.boxes[k][3] for k in ("Eye_L","Eye_R"))
    eye_guard=blend(lower_eye_a,lower_eye_b,t)+4
    top=np.maximum(curve-24,eye_guard)
    bottom=blend(324.,310.,t)
    region=(smooth((x-275)/16)*smooth((373-x)/16)*
            smooth((y-top)/7)*smooth((bottom-y)/18))
    # Match the existing closed-to-open eye timing so the jaw and neckline
    # are taken from the same pose at the change, with one contour visible.
    donor=blend(donor_a,donor_b,smooth((t-.54)/.07))
    return straight(blend(premul(art),donor,(region*strength)[...,None]))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("work","parts","art"):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    data=json.loads((args.work/"frames.json").read_text(encoding="utf-8"))
    rigs=json.loads((args.parts/"verification.json").read_text(encoding="utf-8"))
    a,b=(load_pose(args.art,args.parts,rigs,name,data["crop"]) for name in ("bow-03","bow-04"))
    layouts=[registration(*group) for group in zip((a,b),JAW,CLOTHING)]
    for frame in FRAMES:
        path=args.work/f"Bow{data['frames'][frame]:02d}.png"
        with Image.open(path) as image:
            art=np.asarray(image.convert("RGBA"))
        t=float(smooth((frame-46)/12))
        strength=float(smooth((frame-48)/3)*smooth((57-frame)/3))
        Image.fromarray(recover(art,a,b,layouts,t,strength)).save(path,compress_level=3)


if __name__=="__main__":
    main()
