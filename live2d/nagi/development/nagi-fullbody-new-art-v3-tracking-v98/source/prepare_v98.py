"""Align the elbow rim and the visible back-hair strand at the wave key."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.with_name(ROOT.name.removesuffix("98")+"97")
sys.path.insert(0,str(ROOT.parent/"nagi-fullbody-new-art-v3-tracking-v94/source"))
from prepare_v94 import ART, FRAME, HEIGHT, HOLD, POSE, SCALE, WIDTH, ease, inputs, read_rgba, remap, save_rgba

# Extend the new strand through its taper where it rejoins the lower back hair.
LOWER = (208,347,250,461)
SIDE = (233,304,255,354)


def window(x,y,box,feather):
    l,t,r,b = box
    return (ease((x-l)/feather)*ease((r-x)/feather) *
            ease((y-t)/feather)*ease((b-y)/feather))


def foreground_art(art):
    bg = np.median(art[356:419,193:207],axis=(0,1))
    contrast = np.max(abs(art-bg),axis=2)
    alpha = ease((contrast*255-6)/26)
    premul = np.clip(art-bg*(1-alpha[...,None]),0,alpha[...,None])
    return np.dstack((premul,alpha)).astype(np.float32)


def correspondence(frame,key):
    # Follow the moving elbow edge and the hair as one region during the turn.
    bounds = (184,275,295,474)
    x0,y0,x1,y1 = bounds
    rgb_a,rgb_b = [image[y0:y1,x0:x1] for image in (frame,key)]
    a,b = [cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY) for rgb in (rgb_a,rgb_b)]
    flow = cv2.calcOpticalFlowFarneback(a,b,None,.5,4,23,4,5,1.2,0)
    flow = cv2.GaussianBlur(flow,(0,0),2.2)
    result = np.zeros((HEIGHT,WIDTH,2),dtype=np.float32)
    result[y0:y1,x0:x1] = flow
    return result


def elbow_hair(cel,x0,y0,donor,flow,weight):
    yy,xx = np.mgrid[:cel.shape[0],:cel.shape[1]].astype(np.float32)
    x,y = (xx+x0)*SCALE+20,(yy+y0)*SCALE
    mx,my = x,y
    if flow is not None:
        dx,dy = np.moveaxis(remap(flow,x,y),-1,0)
        mx,my = x+dx,y+dy
    low = window(mx,my,LOWER,10)*.98
    side = window(mx,my,SIDE,7)*.91
    # The upper extent remains below the palm and clear of the cuff seam.
    mix = np.maximum(low,side)*weight*ease((y-303)/16)
    original = np.dstack((cel[...,:3]*cel[...,3:],cel[...,3]))
    target = remap(donor,mx,my)
    updated = original+(target-original)*mix[...,None]

    if flow is not None:
        # Where the edge moves, keep a solid single strand instead of two
        # semitransparent outlines at the old and the new locations.
        alpha = updated[...,3:]
        visible = original[...,3:]
        candidate = target[...,3:]
        transition = ease((abs(candidate-visible)-.22)/.48)*ease((low[...,None]-.19)/.56)
        crisp = ease((alpha-.27)/.46)
        stay_native = ease((.59-weight)/.13)
        edge_alpha = crisp*(1-stay_native)+visible*stay_native
        usable = alpha+(edge_alpha-alpha)*transition*(.80+.20*stay_native)
        updated = np.concatenate((updated[...,:3]*usable/np.maximum(alpha,1e-6),usable),axis=2)

    alpha = updated[...,3:]
    rgb = updated[...,:3]/np.maximum(alpha,1e-6)
    result = np.concatenate((rgb,alpha),axis=2)
    return np.where((mix>0)[...,None],result,cel)


def prepare(base,work):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    with (base/"turn-plates.csv").open(newline="") as stream:
        indices = [r[0] for r in csv.reader(stream)]
    for name in [*inputs(base),"ThinkBrow.png","bow-ear-offsets.csv","bow-lid-ink.csv",
                 *(f"{part}{index}.png" for part in ("ThinkSkin","ThinkBrowExtension") for index in indices)]:
        copyfile(base/name,work/name)
    copyfile(base/ART,work/ART)
    java = work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v97","tracking-v98")
                    .replace("追従 v97","追従 v98"),encoding="utf-8")
    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        rows = list(csv.reader(stream))
    poses = {int(row[4]):row for row in rows if row[0].startswith("WaveJoined19_")}
    with Image.open(work/ART) as im:
        art = np.asarray(im.convert("RGB"),dtype=np.float32)/255
    donor = foreground_art(art)
    raw = np.memmap(base/"v97-wave.rgb",mode="r",dtype=np.uint8).reshape(-1,HEIGHT,WIDTH,3)
    key = raw[HOLD+FRAME]
    weights = {-3:.11,-2:.28,-1:.66,0:1.,1:.77,2:.47,3:.20}

    for offset,weight in weights.items():
        row = poses[POSE+offset]
        name,x,y = row[:3]
        x,y = int(x),int(y)
        sprite = read_rgba(base/(name+".png"))
        flow = None if offset==0 else correspondence(raw[HOLD+FRAME+offset],key)
        # Give the fitted strand enough room even when it extends past the
        # current cel's left or lower edge. The existing canvas origin is fixed.
        padding = 12
        cel = np.zeros((sprite.shape[0]+padding*2,sprite.shape[1]+padding*2,4),dtype=np.float32)
        cel[padding:padding+sprite.shape[0],padding:padding+sprite.shape[1]] = sprite
        edited = elbow_hair(cel,x-padding,y-padding,donor,flow,weight)
        # Preserve the previous bounds unless the changed silhouette needs room.
        changed = np.argwhere(edited[...,3] > .5/255)
        y1,x1 = np.minimum(changed.min(axis=0),padding)
        y2,x2 = np.maximum(changed.max(axis=0)+1,(padding+sprite.shape[0],padding+sprite.shape[1]))
        save_rgba(work/(name+".png"),edited[y1:y2,x1:x2])
        row[1:3] = [str(x-padding+x1),str(y-padding+y1)]
    with (work/"sprites.csv").open("w",newline="",encoding="ascii") as stream:
        csv.writer(stream).writerows(rows)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    prepare(args.base,args.work)
