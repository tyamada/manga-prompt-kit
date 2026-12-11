"""Register the collar, ribbon and left rear hair, then stabilize entry widths."""
import argparse
import json
from pathlib import Path
import sys

import cv2
import numpy as np
from PIL import Image
from psd_tools import PSDImage

SHARED = Path(__file__).resolve().parents[2]/"nagi-fullbody-new-art-v3-bow-rig-v1"
sys.path.insert(0,str(SHARED/"source"))
from prepare_bow import GRID, X, Y, X0, Y0, blend, remap, smooth, warp_maps, Pose

# Paired points on the drawings: neckline, collar tips, knot, wing
# corners and tails, upper shoulder seam and the hair at the seam.
COLLAR_POINTS = np.array([
    [(307,205),(336,205),(320,200),(321,229),(294,222),(352,222),
     (308,227),(337,227),(293,246),(354,246),(323,245),(323,249),
     (323,256),(300,262),(348,262),(312,280),(333,281),(324,267),
     (243,244),(278,231),(254,240),(239,255),(237,276),(235,293)],
    [(306,222),(336,222),(320,229),(321,251),(294,226),(352,225),
     (308,246),(337,246),(293,265),(354,265),(323,263),(323,268),
     (323,276),(300,281),(348,281),(312,300),(333,300),(324,285),
     (243,244),(279,233),(254,241),(239,255),(237,276),(235,294)],
],dtype=np.float32)


def left_edge(art, row):
    return X0+np.flatnonzero(art[row-Y0,:,3]>128)[0]


def load_pose(art,parts,rigs,name,crop):
    with Image.open(art/(name+".png")) as image:
        rgba=np.array(image.convert("RGBA").crop(crop))
    layers={layer.name:layer.bbox for layer in PSDImage.open(parts/"psd"/(name+".psd"))}
    pose=Pose(rgba,layers,rigs[name]["arm_pivots_px"])
    pose.set_color(rgba)
    return pose


def controls(pose, detail):
    hair = [(left_edge(pose.art,row),row) for row in (200,220,238,270,292,318,344,372)]
    # Drop the broad ribbon guides and the two shoulder pivots where the
    # replacement guides describe actual painted lines.
    points = np.concatenate((pose.points[:37],pose.points[42:47],
                             pose.points[48:58],pose.points[59:]))
    local = np.asarray([*detail,*hair],dtype=np.float32)-np.array([X0,Y0],dtype=np.float32)
    return np.concatenate((points,local))


def premul(art):
    pixels=art.astype(np.float32)/255
    pixels[:,:,:3] *= pixels[:,:,3:4]
    return pixels


def straight(pixels):
    rgb=pixels[:,:,:3]/np.maximum(pixels[:,:,3:4],1e-6)
    return np.uint8(np.rint(np.clip(np.dstack((rgb,pixels[:,:,3])),0,1)*255))


def repair(art,a,b,points,t):
    ma,mb=warp_maps(*points,t)
    ca,cb=remap(premul(a.art),ma),remap(premul(b.art),mb)
    x,y=X+X0,Y+Y0
    ribbon_y=blend(246.,265.,t)
    chin_y=blend(202.,229.,t)
    collar = (smooth((x-270)/15)*smooth((373-x)/14)*
              smooth((y-chin_y-5)/12)*smooth(((ribbon_y+54)-y)/20))
    hair=(smooth((287-x)/16)*smooth((y-185)/28)*smooth((375-y)/31))
    # Keep each narrow ink contour connected. The landmarks move it
    # between the drawings before its source color is handed over.
    shoulder_mix=smooth((t-.46)/.08)
    collar_mix=smooth((t-.23)/.54)
    color_mix=blend(collar_mix,shoulder_mix,smooth((283-x)/14))
    donor=blend(ca,cb,color_mix[...,None])
    strength=smooth(t/.24)*smooth((1-t)/.24)
    weight=strength*np.maximum(collar,hair)
    return straight(blend(premul(art),donor,weight[...,None]))


def row_width(mask, first, last):
    widths=[]
    for row in mask[first-Y0:last-Y0]:
        nonzero=np.flatnonzero(row)
        if len(nonzero):
            widths.append(nonzero[-1]-nonzero[0]+1)
    return float(np.median(widths))


def ease_targets(frame,points):
    for (first,a),(last,b) in zip(points,points[1:]):
        if frame<=last:
            return blend(a,b,float(smooth((frame-first)/(last-first))))
    return points[-1][1]


def stabilize(art,frame):
    mask=art[:,:,3]>160
    crown=np.where(mask)[0].min()+Y0
    measured=[row_width(mask,*rows) for rows in ((crown+35,crown+88),(225,260),(260,320),(320,365))]
    # Use the opening silhouette as a sizing guide and allow the expected
    # narrowing as the torso lowers. The deepest key returns to its source.
    targets=(
        ((4,130),(13,129),(24,128),(37,126)),
        ((4,170),(13,165),(24,159),(37,150)),
        ((4,193),(13,185),(24,181),(37,175)),
        ((4,224),(13,211),(24,203),(37,201)),
    )
    scale=[max(1,ease_targets(frame,curve)/width) for curve,width in zip(targets,measured)]
    envelope=float(smooth((frame-4)/3)*smooth((37-frame)/6))
    gain=np.interp(Y[:,0]+Y0,[crown+67,184,242,291,343,385],
                   [scale[0],scale[0],scale[1],scale[2],scale[3],1])
    gain=cv2.GaussianBlur(gain.astype(np.float32)[:,None],(1,19),0)[:,0]
    factor=1+(gain-1)*envelope*smooth((381-(Y[:,0]+Y0))/13)
    center=320-X0
    mapping=GRID.copy()
    mapping[:,:,0]=center+(X-center)/factor[:,None]
    return straight(remap(premul(art),mapping))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("work","parts","art"):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    meta=json.loads((args.work/"frames.json").read_text(encoding="utf-8"))
    rigs=json.loads((args.parts/"verification.json").read_text(encoding="utf-8"))
    a,b=(load_pose(args.art,args.parts,rigs,name,meta["crop"]) for name in ("bow-01","bow-02"))
    anchors=[controls(pose,details) for pose,details in zip((a,b),COLLAR_POINTS)]
    seen=set()
    for frame in range(5,37):
        cel=meta["frames"][frame]
        if cel in seen:
            raise ValueError("Entry correction unexpectedly targets a repeated drawing")
        seen.add(cel)
        path=args.work/f"Bow{cel:02d}.png"
        with Image.open(path) as image:
            art=np.array(image.convert("RGBA"))
        if 14<=frame<=23:
            t=float(smooth((frame-13)/11))
            art=repair(art,a,b,anchors,t)
        art=stabilize(art,frame)
        Image.fromarray(art).save(path,compress_level=3)


if __name__=="__main__":
    main()
