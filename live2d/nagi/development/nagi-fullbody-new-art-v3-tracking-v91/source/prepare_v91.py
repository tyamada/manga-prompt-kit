"""Fit a single thumb contour and the finger gaps to the 1.77 second artwork."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT.parent
OLD = ROOT.with_name(ROOT.name.removesuffix("91")+"90")
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v88/source"))
from prepare_v88 import ART, HEIGHT, HOLD, SCALE, WIDTH, authored_fingers, ease, inputs, lavender, remap

FRAME = 53
POSE = 49
BACKGROUND = np.array((244,245,248),dtype=np.float32)/255


def window(x,y,x0,y0,x1,y1,feather):
    return (ease((x-x0)/feather)*ease((x1-x)/feather) *
            ease((y-y0)/feather)*ease((y1-y)/feather))


def thumb_center(y):
    return np.interp(y,(242,250,258,267,275,281),(190,192,196,200,204,205)).astype(np.float32)


def fit_thumb(before, art):
    top,bottom,left,right = 220,365,125,262
    y,x = np.mgrid[top:bottom,left:right].astype(np.float32)
    a = before[top:bottom,left:right]
    b = art[top:bottom,left:right]
    focus = ease((5-abs(x-thumb_center(y[:,0])[:,None]))/4)*ease((y-244)/4)*ease((280-y)/6)
    offsets = np.linspace(-1.2,1.2,25,dtype=np.float32)
    errors = []
    for offset in offsets:
        moved = remap(a,x-left-offset,y-top)
        errors.append(np.mean(abs(moved-b)*focus[...,None],axis=(1,2)))
    chosen = offsets[np.argmin(np.asarray(errors)+.00006*offsets[:,None]**2,axis=0)]
    filtered = cv2.GaussianBlur(chosen[:,None],(1,13),2.3)[:,0]
    return y[:,0],filtered


def adjust(image,x0,y0,art,before):
    old = np.asarray(image.convert("RGBA"),dtype=np.float32)/255
    rgba = np.dstack((old[...,:3]*old[...,3:],old[...,3]))
    yy,xx = np.mgrid[:old.shape[0],:old.shape[1]].astype(np.float32)
    x,y = (xx+x0)*SCALE+20,(yy+y0)*SCALE
    ys,shifts = fit_thumb(before,art)
    thumb_side = ease((7-abs(x-thumb_center(y[:,0])[:,None]))/4) * ease((y-243)/4)*ease((280-y)/5)
    dx = 1.20*np.interp(y,ys,shifts).astype(np.float32)*thumb_side
    warped = remap(rgba,xx-dx/SCALE,yy)

    # Transfer just the narrow web and finger-side region. The core of the
    # hand and the sleeve-to-wrist join stay outside both silhouette edits.
    gap = .25*window(x,y,137,244,174,285,4)
    mixed = warped+(remap(authored_fingers(art),x,y)-warped)*gap[...,None]
    alpha = mixed[...,3:]
    rgb = mixed[...,:3]/np.maximum(alpha,1e-7)
    cloth = window(x,y,201,311,244,350,7)
    target = remap(art,x,y)
    observed = remap(before,x,y)
    tint = cloth*lavender(observed)*lavender(target)*ease((alpha[...,0]-.97)/.025)
    # Use the rendered residual so the adjustment compensates for the
    # filtered sleeve line instead of changing the cuff silhouette.
    rgb += np.clip(target-observed,-.09,.09)*(.55*tint)[...,None]
    edited = np.concatenate((rgb,alpha),axis=2)
    return np.where(((thumb_side+gap+tint)>0)[...,None],edited,old)


def prepare(base,work):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    with (base/"turn-plates.csv").open(newline="") as stream:
        indices = [row[0] for row in csv.reader(stream)]
    assets = [*inputs(base),"ThinkBrow.png","bow-ear-offsets.csv","bow-lid-ink.csv",
              *(f"{kind}{index}.png" for kind in ("ThinkSkin","ThinkBrowExtension") for index in indices)]
    for name in assets:
        copyfile(base/name,work/name)
    copyfile(base/ART,work/ART)
    java = work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v90","tracking-v91")
                    .replace("追従 v90","追従 v91"),encoding="utf-8")
    name = f"WaveJoined19_{POSE:03}.png"
    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        sprite = next(row for row in csv.reader(stream) if row[0]+".png"==name)
    x,y = map(int,sprite[1:3])
    art = np.asarray(Image.open(work/ART).convert("RGB"),dtype=np.float32)/255
    raw = np.memmap(base/"v90-wave.rgb",mode="r",dtype=np.uint8).reshape(-1,HEIGHT,WIDTH,3)
    before = raw[HOLD+FRAME].astype(np.float32)/255
    with Image.open(base/name) as image:
        updated = adjust(image,x,y,art,before)
    Image.fromarray(np.rint(np.clip(updated,0,1)*255).astype(np.uint8)).save(work/name,optimize=True)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    prepare(args.base,args.work)
