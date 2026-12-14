"""Refine finger spacing and cloth folds in the 1.77 second wave key."""
import argparse
import csv
from pathlib import Path
import sys
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT.parent
OLD = ROOT.with_name(ROOT.name.removesuffix("88") + "86")
sys.path.insert(0, str(OLD/"source"))
from prepare_v86 import inputs, ease, SCALE, HEIGHT, WIDTH, HOLD
sys.path.insert(0, str(DEV/"nagi-fullbody-new-art-v3-tracking-v29/source"))
from prepare_wave_fingers_cuff import hand_coordinates, read_sprite, SX, SY

PEAK = 49
RADIUS = 5
ART = "wave-053-registered.png"


def distal_mask(x, y):
    # Keep the entire wrist, thenar region and the center of the palm fixed.
    fingers = (ease((x-130)/8)*ease((190-x)/13) *
               ease((y-231)/7)*ease((293-y)/10))
    thumb = (ease((x-178)/7)*ease((207-x)/8) *
             ease((y-241)/7)*ease((277-y)/11))
    return np.maximum(fingers, thumb)


def cloth_mask(x, y):
    # Keep the cuff seam and limit the transfer to folds inside the sleeve.
    forearm = (ease((x-197)/8)*ease((248-x)/11) *
               ease((y-307)/10)*ease((359-y)/11))
    return forearm


def source_color(cel):
    """Premultiply the existing art without changing hidden RGB outside edits."""
    return np.dstack((cel[...,:3]*cel[...,3:4], cel[...,3]))


def remap(image, x, y):
    return cv2.remap(image, x.astype(np.float32), y.astype(np.float32), cv2.INTER_LINEAR)


def authored_fingers(art):
    # The reference has a nearly uniform neutral backdrop beside the hand.
    # Remove it at the edges so the alpha interpolates cleanly with the cel.
    bg = np.median(art[217:231,132:191],axis=(0,1))
    distance = np.max(abs(art-bg),axis=2)
    alpha = ease((255*distance-6)/29)
    premult = np.clip(art-bg*(1-alpha[...,None]),0,alpha[...,None])
    return np.dstack((premult,alpha)).astype(np.float32)


def lavender(rgb):
    # Exclude the hand, hair and outline, retaining the shaded blouse fabric.
    r,g,b = np.moveaxis(rgb,-1,0)
    return ease((r-.30)/.17)*ease((b-r+.015)/.045)*ease((g-r+.13)/.09)


def contour_flow(before, art):
    """Get a bounded backward map at the key for use on nearby single silhouettes."""
    rgb_target = np.rint(art*255).astype(np.uint8)
    grey = lambda rgb: cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    flow = cv2.calcOpticalFlowFarneback(grey(rgb_target), grey(before), None,
                                        .5, 3, 15, 4, 5, 1.1, 0)
    flow = cv2.GaussianBlur(flow, (0,0), 1.3)
    flow *= np.minimum(1, 1.7/np.maximum(np.linalg.norm(flow,axis=2),1e-6))[...,None]
    return flow


def reshape(cel, reference, art, donor, flow, weight, peak):
    center, direction = hand_coordinates(cel)
    ref_center, ref_direction = reference
    cos = np.dot(ref_direction,direction)
    sin = ref_direction[0]*direction[1]-ref_direction[1]*direction[0]
    sx,sy = SX-center[0],SY-center[1]
    x = sx*cos+sy*sin+ref_center[0]
    y = -sx*sin+sy*cos+ref_center[1]
    finger = distal_mask(x,y) * weight * (.97 if peak else .84)
    cloth = cloth_mask(x,y) * weight**1.65
    # Cuff and palm share the existing cel; only the distal alpha is replaced.
    premult = source_color(cel)
    if peak:
        mixed = premult + (remap(donor,x,y)-premult)*finger[...,None]
    else:
        # Sample one contour per pose. Fading two different finger silhouettes
        # around the key would show duplicate outlines during the return.
        dx,dy = np.moveaxis(remap(flow,x,y),-1,0)
        u = (SX-20)/SCALE + (dx*cos-dy*sin)*finger/SCALE
        v = SY/SCALE + (dx*sin+dy*cos)*finger/SCALE
        moved = remap(premult,u,v)
        alpha = moved[...,3:4]
        edge = alpha - cv2.GaussianBlur(alpha[...,0],(0,0),.65)[...,None]
        sharpened = np.clip(alpha+edge*finger[...,None]*.42,0,1)
        mixed = np.dstack((moved[...,:3]*sharpened/np.maximum(alpha,1e-6),sharpened))
    a = mixed[...,3:4]
    rgb = mixed[...,:3]/np.maximum(a,1e-6)
    donor_rgb = remap(art,x,y)
    inside = ease((cel[...,3]-.90)/.09)
    fabric = cv2.GaussianBlur(lavender(cel[...,:3])*lavender(donor_rgb),(0,0),.9)
    rgb += (donor_rgb-rgb) * (cloth*inside*fabric*(.88 if peak else .69))[...,None]
    updated = np.concatenate((rgb,a),axis=2)
    touched = (finger>0) | (cloth*inside*fabric>0)
    return np.where(touched[...,None],updated,cel)


def prepare(base, work):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    indices = [r[0] for r in csv.reader((base/"turn-plates.csv").open(newline=""))]
    assets = [*inputs(base),"ThinkBrow.png","bow-ear-offsets.csv","bow-lid-ink.csv",
              *(f"{part}{index}.png" for part in ("ThinkSkin","ThinkBrowExtension") for index in indices)]
    for name in assets:
        copyfile(base/name,work/name)
    copyfile(base/ART,work/ART)
    java = work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v86","tracking-v88")
                    .replace("追従 v86","追従 v88"),encoding="utf-8")
    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        rows = list(csv.reader(stream))
    by_pose = {int(row[4]):row for row in rows if row[0].startswith("WaveJoined19_")}
    reference = hand_coordinates(read_sprite(base,by_pose[PEAK]))
    art = np.asarray(Image.open(work/ART).convert("RGB"),dtype=np.float32)/255
    donor = authored_fingers(art)
    raw = np.memmap(base/"v86-motion-preview.rgb",mode="r",dtype=np.uint8).reshape(-1,HEIGHT,WIDTH,3)
    flow = contour_flow(raw[1+HOLD+53],art)
    for pose in range(PEAK-RADIUS+1,PEAK+RADIUS):
        row = by_pose[pose]
        name,x,y = row[:3]
        cel = read_sprite(base,row)
        weight = float(ease(1-abs(pose-PEAK)/RADIUS))
        changes = reshape(cel,reference,art,donor,flow,weight,pose==PEAK)
        pixels = np.rint(np.clip(changes,0,1)*255).astype(np.uint8)
        with Image.open(base/f"{name}.png") as original:
            box = (int(x),int(y),int(x)+original.width,int(y)+original.height)
        Image.fromarray(pixels).crop(box).save(work/f"{name}.png",optimize=True)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    prepare(args.base,args.work)
