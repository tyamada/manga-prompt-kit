"""Match the deepening bow's collar and left hair tip to the source artwork."""
import argparse
import json
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image

V4 = Path(__file__).resolve().parents[2]/"nagi-fullbody-new-art-v3-bow-rig-v4"
sys.path.insert(0,str(V4/"source"))
from refine_bow_entry import (X, Y, X0, Y0, blend, controls, load_pose,
                             premul, remap, smooth, straight, warp_maps)

FRAMES = range(27,36)
# Neckline, lapels, ribbon knot/wings/tips and shoulder seams in bow 02/03.
GUIDES = np.array([
    [(306,222),(336,222),(321,229),(322,249),(292,224),(352,225),
     (309,245),(337,245),(293,265),(354,266),(323,263),(323,268),
     (323,276),(300,281),(348,281),(312,300),(333,300),(324,285),
     (243,246),(279,233),(255,241),(238,256),(235,277),(236,295),
     (398,246),(365,232),(390,241),(406,256)],
    [(306,269),(336,269),(322,275),(323,287),(294,268),(350,264),
     (308,285),(336,285),(293,299),(355,299),(323,298),(323,303),
     (323,309),(300,317),(349,317),(312,330),(333,330),(324,319),
     (242,258),(272,245),(255,251),(237,269),(234,286),(235,306),
     (396,258),(365,243),(387,250),(405,270)],
],dtype=np.float32)
FORK_ROWS = ((294,331,366,394,422,446),(294,326,350,391,422,446))


def edge_profile(art):
    rows=np.arange(Y.shape[0])+Y0
    mask=art[:,:,3]>140
    sampled=[np.flatnonzero(mask[i])[0] for i in range(290-Y0,446-Y0+1)]
    edge=np.interp(rows,np.arange(290,447),sampled)
    return cv2.GaussianBlur(edge.astype(np.float32)[:,None],(1,7),0)[:,0]


def collar(a,b,points,t):
    ma,mb=warp_maps(*points,t)
    source_a,source_b=remap(premul(a.art),ma),remap(premul(b.art),mb)
    x,y=X+X0,Y+Y0
    chin=blend(229.,275.,t)
    shoulder=blend(247.,258.,t)
    top=blend(shoulder-14,chin+5,smooth((51-abs(x-322))/26))
    neck=(smooth((x-236)/23)*smooth((408-x)/23)*smooth((y-top)/13)*
          smooth(((blend(302.,329.,t)+25)-y)/25))
    # The artwork defines both shadows. Keep the line from one registered
    # drawing at a time near the shoulder; the colors between lines can blend.
    ink=smooth((t-.46)/.075)
    center=smooth((55-abs(x-322))/20)
    shift=blend(ink,smooth((t-.29)/.39),center)
    return blend(source_a,source_b,shift[...,None]),neck


def rear_hair(a,b,t):
    rows=np.arange(Y.shape[0])+Y0
    forks=blend(np.array(FORK_ROWS[0]),np.array(FORK_ROWS[1]),t)
    original_edges=[edge_profile(pose.art) for pose in (a,b)]
    y_coords=[np.interp(rows,forks,src) for src in FORK_ROWS]
    edges=[np.interp(src,rows,edge) for src,edge in zip(y_coords,original_edges)]
    target_edge=blend(*edges,t)
    # Sample a complete foreground lock and its transparent gap together.
    # Remapping the outline per row keeps the small strands continuous.
    pos=smooth((t-.44)/.14)
    if pos<.5:
        index=0
        pose=a
    else:
        index=1
        pose=b
    mx=X+(edges[index]-target_edge)[:,None]
    y_map=np.broadcast_to((y_coords[index]-Y0)[:,None],Y.shape)
    coords=np.dstack((mx,y_map)).astype(np.float32)
    fixed=remap(premul(pose.art),coords)
    right=target_edge[:,None]+23
    weight=(smooth((right-X)/10)*smooth((Y+Y0-316)/20)*
            smooth((418-Y-Y0)/20))
    return fixed,weight


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("work","parts","art"):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    data=json.loads((args.work/"frames.json").read_text(encoding="utf-8"))
    rigs=json.loads((args.parts/"verification.json").read_text(encoding="utf-8"))
    a,b=(load_pose(args.art,args.parts,rigs,name,data["crop"]) for name in ("bow-02","bow-03"))
    points=[controls(pose,guide) for pose,guide in zip((a,b),GUIDES)]
    for frame in FRAMES:
        path=args.work/f"Bow{data['frames'][frame]:02d}.png"
        with Image.open(path) as image:
            original=np.asarray(image.convert("RGBA"))
        t=float(smooth((frame-24)/13))
        strength=float(smooth((frame-26)/3)*smooth((37-frame)/3))
        color,neck=collar(a,b,points,t)
        hair,edge=rear_hair(a,b,t)
        result=blend(premul(original),color,(neck*strength)[...,None])
        result=blend(result,hair,(edge*strength)[...,None])
        Image.fromarray(straight(result)).save(path,compress_level=3)


if __name__=="__main__":
    main()
