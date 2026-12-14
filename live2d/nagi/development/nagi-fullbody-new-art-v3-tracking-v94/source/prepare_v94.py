"""Fit the free cuff edge to the wave artwork without moving the wrist."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.with_name(ROOT.name.removesuffix("94")+"93")
sys.path.insert(0,str(OLD/"source"))
from prepare_v93 import (ART, BACKGROUND, FRAME, HEIGHT, HOLD, POSE, SCALE, WIDTH,
                         ease, inputs, read_rgba, remap, save_rgba)

TRACE_ROWS = np.arange(305,340)
FIT_ROWS = slice(4,29)


def edge_trace(image):
    # At these rows the first foreground edge is the free side of the cuff.
    delta = np.max(abs(image[305:340,186:230]-BACKGROUND),axis=2)
    crossing = delta>.24
    if not crossing.any(axis=1).all():
        raise ValueError("A cuff edge is absent from the registered crop")
    high = crossing.argmax(axis=1)
    if np.any(high==0):
        raise ValueError("The cuff edge touches the left search boundary")
    rows = np.arange(len(high))
    low,upper = delta[rows,high-1],delta[rows,high]
    return (186+high-1+np.clip((.24-low)/np.maximum(upper-low,1e-6),0,1)).astype(np.float32)


def fit_edge(cel,x0,y0,before,art):
    yy,xx = np.mgrid[:cel.shape[0],:cel.shape[1]].astype(np.float32)
    x,y = (xx+x0)*SCALE+20,(yy+y0)*SCALE
    old_edge,art_edge = edge_trace(before),edge_trace(art)
    offset = cv2.GaussianBlur((art_edge-old_edge)[:,None],(1,5),.95)[:,0]
    center = np.interp(y[:,0],TRACE_ROWS,old_edge).astype(np.float32)[:,None]
    dx = np.interp(y[:,0],TRACE_ROWS,offset).astype(np.float32)[:,None]
    vertical = ease((y-305)/4)*ease((338-y)/6)
    edge_weight = ease((7-abs(x-center))/4)*vertical

    rgba = np.dstack((cel[...,:3]*cel[...,3:],cel[...,3]))
    warped = remap(rgba,xx-.8*dx*edge_weight/SCALE,yy)

    # Correct the local shadow after the outline warp so the antialiased
    # contour stays a single line. Leave the interior stitching and wrist fixed.
    sy,sx = np.mgrid[:HEIGHT,:WIDTH].astype(np.float32)
    tx,ty = (sx-20)/SCALE-x0,sy/SCALE-y0
    old_screen,new_screen = [remap(asset,tx,ty) for asset in (rgba,warped)]
    change = new_screen-old_screen
    predicted = before+change[...,:3]-BACKGROUND*change[...,3:]
    residual = np.clip(remap(art-predicted,x,y),-.15,.15)
    shade_weight = ease((5-abs(x-center))/2)*ease((y-306)/4)*ease((338-y)/6)
    warped[...,:3] = np.clip(warped[...,:3]+residual*(.48*shade_weight)[...,None],0,warped[...,3:])
    alpha = warped[...,3:]
    improved = np.dstack((warped[...,:3]/np.maximum(alpha,1e-7),alpha))
    return np.where(((edge_weight+shade_weight)>0)[...,None],improved,cel)


def prepare(base,work):
    cv2.setNumThreads(2)
    work.mkdir(parents=True,exist_ok=True)
    with (base/"turn-plates.csv").open(newline="") as stream:
        indices = [row[0] for row in csv.reader(stream)]
    for name in [*inputs(base),"ThinkBrow.png","bow-ear-offsets.csv","bow-lid-ink.csv",
                 *(f"{kind}{i}.png" for kind in ("ThinkSkin","ThinkBrowExtension") for i in indices)]:
        copyfile(base/name,work/name)
    copyfile(base/ART,work/ART)
    java = work/"TrackingModel.java"
    java.write_text(java.read_text(encoding="utf-8").replace("tracking-v93","tracking-v94")
                    .replace("追従 v93","追従 v94"),encoding="utf-8")
    name = f"WaveJoined19_{POSE:03}.png"
    with (base/"sprites.csv").open(newline="",encoding="ascii") as stream:
        row = next(row for row in csv.reader(stream) if row[0]+".png"==name)
    x,y = map(int,row[1:3])
    cel = read_rgba(base/name)
    with Image.open(work/ART) as image:
        art = np.asarray(image.convert("RGB"),dtype=np.float32)/255
    raw = np.memmap(base/"v93-wave.rgb",mode="r",dtype=np.uint8).reshape(-1,HEIGHT,WIDTH,3)
    before = raw[HOLD+FRAME].astype(np.float32)/255
    improved = fit_edge(cel,x,y,before,art)
    save_rgba(work/name,improved)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    prepare(args.base,args.work)
